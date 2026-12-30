"""从两个成品 APK 核实覆盖条件。仅使用公开安装包，不需要签名私钥。"""
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

PACKAGE = "com.shiomi.seabreezewindchime"
DOWNLOAD = "https://github.com/seven-2077/seabreeze-windchime/releases/download/v"


def version_tuple(value):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+){2,3}", value):
        raise ValueError("版本格式不受支持")
    values = tuple(map(int, value.split(".")))
    return values + (0,) * (4 - len(values))


def check_upgrade(old, new, published_max=0):
    if old["package"] not in (PACKAGE, PACKAGE + ".preview") or old["package"] != new["package"]:
        raise ValueError("不是同一渠道的包名，不能覆盖升级")
    if not old["certs"] or old["certs"] != new["certs"]:
        raise ValueError("签名身份不一致，暂停发行并单独核对")
    if new["code"] <= max(published_max, old["code"]):
        raise ValueError("新构建号没有超过旧包或已发行的最高构建号")
    if version_tuple(new["version"]) < version_tuple(old["version"]):
        raise ValueError("玩家可见版本发生倒退")
    if new["min_sdk"] > old["min_sdk"] or not old["abis"] or not old["abis"] <= new["abis"]:
        raise ValueError("原来支持的 Android 系统或处理器未完全保留")


def program_fields(file, new):
    if new["package"] != PACKAGE or not re.fullmatch(r"[A-Za-z0-9_.-]+\.apk", file.name):
        raise ValueError("仅正式 APK 可生成发行字段，请使用英文文件名")
    version = new["version"]
    version_tuple(version)
    size = file.stat().st_size
    if not size:
        raise ValueError("不能发布空文件")
    digest = hashlib.sha256()
    with file.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1048576), b""):
            digest.update(chunk)
    return {"latest_apk_version": version, "latest_apk_url": DOWNLOAD + version + "/" + file.name,
            "latest_apk_sha256": digest.hexdigest(), "latest_apk_size_bytes": size,
            "latest_apk_size_mb": (size + 1048575) // 1048576}


def identity(apk, sdk, env):
    tools = sdk / "rapt/Sdk/build-tools/35.0.0"
    meta = subprocess.check_output([tools / "aapt2.exe", "dump", "badging", apk],
                                   env=env).decode("utf8", "replace")
    report = subprocess.check_output([tools / "apksigner.bat", "verify", "--print-certs", apk],
                                     env=env, stderr=subprocess.STDOUT).decode("utf8", "replace")
    certs = set(re.findall(r"(?m)^Signer #\d+ certificate SHA-256 digest: ([0-9a-fA-F]{64})", report))
    fields = dict(re.findall(r"(\w+)='([^']*)'", meta.splitlines()[0]))
    minimum = re.search(r"(?m)^(?:minSdkVersion|sdkVersion):'(\d+)'", meta)
    native = re.search(r"(?m)^native-code: (.*)$", meta)
    if not certs or not minimum or not native:
        raise ValueError("成品证书、最低系统或 ABI 信息不完整")
    return {"package": fields["name"], "version": fields["versionName"], "code": int(fields["versionCode"]),
            "certs": certs, "min_sdk": int(minimum.group(1)), "abis": set(re.findall(r"'([^']+)'", native.group(1)))}


def main():
    import os
    from build_android_apk import resolve_tools
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("previous", type=Path)
    cli.add_argument("candidate", type=Path)
    cli.add_argument("--published-max", type=int, default=0, help="历史已发行的最大 versionCode")
    cli.add_argument("--program-out", type=Path, help="仅写入新的本地发行字段草稿，不上传")
    cli.add_argument("--prepare-dir", type=Path, help="单独准备本地 v2 目录的程序更新，不上传")
    cli.add_argument("--dry-run", action="store_true", help="仅检查发行字段及目录，不写入")
    args = cli.parse_args()
    if args.dry_run and not args.prepare_dir:
        cli.error("请指定 --prepare-dir")
    if args.prepare_dir and args.program_out:
        cli.error("生成草稿和准备目录请分两次执行")
    sdk, jdk = resolve_tools()
    env = dict(os.environ, JAVA_HOME=str(jdk), PATH=str(jdk / "bin") + os.pathsep + os.environ["PATH"])
    old, new = [identity(p.resolve(strict=True), sdk, env) for p in (args.previous, args.candidate)]
    try:
        check_upgrade(old, new, args.published_max)
        if args.program_out or args.prepare_dir:
            if version_tuple(old["version"]) >= version_tuple(new["version"]):
                raise ValueError("自动更新比较版本名，须使用更高的可见版本")
            fields = program_fields(args.candidate, new)
            if args.prepare_dir:
                from build_reading_content import prepare_program
                ready = prepare_program(fields, args.prepare_dir, dry_run=args.dry_run)
                print("仅校验" if args.dry_run else "本地已准备", "v2 修订", ready["revision"], "未上传")
            else:
                with args.program_out.open("x", encoding="utf8") as stream:
                    json.dump(fields, stream, ensure_ascii=False, indent=2)
                    stream.write("\n")
    except ValueError as error:
        cli.error(str(error))
    print("覆盖条件通过", old["package"], old["version"], old["code"], "→", new["version"], new["code"],
          "最低系统", new["min_sdk"], "处理器", sorted(new["abis"]), "签名一致")


if __name__ == "__main__":
    main()
