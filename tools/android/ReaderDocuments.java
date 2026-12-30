package org.renpy.android;

import android.app.Activity;
import android.content.Intent;
import android.net.Uri;
import java.io.ByteArrayOutputStream;
import java.io.InputStream;
import android.os.ParcelFileDescriptor;
import java.nio.charset.StandardCharsets;
import java.text.SimpleDateFormat;
import java.util.Date;
import java.util.Locale;

// 仅通过系统选择器访问玩家选中的单份文件，不保存 URI 或申请整个存储的权限。
public final class ReaderDocuments {
    private static final int SAVE = 27491, OPEN = 27492, LIMIT = 4 * 1024 * 1024;
    private static volatile int request;
    private static volatile String reply = "";
    private static String exportData;

    private ReaderDocuments() {}

    public static synchronized boolean begin(boolean saving, String data) {
        final Activity owner = PythonSDLActivity.mActivity;
        if (owner == null || request != 0 || owner.isFinishing()) return false;
        final int code = saving ? SAVE : OPEN;
        request = code;
        exportData = data;
        reply = "";
        owner.runOnUiThread(new Runnable() {
            @Override public void run() {
                try {
                    Intent intent = new Intent(code == SAVE ? Intent.ACTION_CREATE_DOCUMENT : Intent.ACTION_OPEN_DOCUMENT);
                    intent.addCategory(Intent.CATEGORY_OPENABLE);
                    intent.setType("application/json");
                    if (code == SAVE) {
                        String stamp = new SimpleDateFormat("yyyyMMdd-HHmmss", Locale.ROOT).format(new Date());
                        intent.putExtra(Intent.EXTRA_TITLE, "Shiomi-" + stamp + ".json");
                    }
                    owner.startActivityForResult(intent, code);
                } catch (Exception e) { reply = "error"; }
            }
        });
        return true;
    }

    public static boolean complete(final Activity owner, final int code, int status, Intent data) {
        if (code != SAVE && code != OPEN) return false;
        if (request != code) return true;
        if (status != Activity.RESULT_OK || data == null || data.getData() == null) {
            reply = "cancel";
            return true;
        }
        final Uri uri = data.getData();
        if (!"content".equals(uri.getScheme())) {
            reply = "error";
            return true;
        }
        new Thread(new Runnable() {
            @Override public void run() {
                try {
                    if (code == SAVE) {
                        ParcelFileDescriptor file = owner.getContentResolver().openFileDescriptor(uri, "wt");
                        try (ParcelFileDescriptor.AutoCloseOutputStream out = new ParcelFileDescriptor.AutoCloseOutputStream(file)) {
                            out.write(exportData.getBytes(StandardCharsets.US_ASCII));
                            out.flush();
                            // 普通文件要同步。云端提供者的管道没有可同步的本地文件描述符。
                            if (file.getStatSize() >= 0) out.getFD().sync();
                        }
                        reply = "saved";
                    } else {
                        ByteArrayOutputStream buffer = new ByteArrayOutputStream();
                        try (InputStream in = owner.getContentResolver().openInputStream(uri)) {
                            byte[] bytes = new byte[16384];
                            int n;
                            while ((n = in.read(bytes)) != -1) {
                                if (buffer.size() + n > LIMIT) {
                                    reply = "invalid";
                                    return;
                                }
                                buffer.write(bytes, 0, n);
                            }
                        }
                        String text = new String(buffer.toByteArray(), StandardCharsets.US_ASCII);
                        reply = text.indexOf(0) >= 0 ? "invalid" : "read:" + text;
                    }
                } catch (Exception e) { reply = "error"; }
            }
        }, "ShiomiDocuments").start();
        return true;
    }

    public static synchronized String take() {
        String result = reply;
        if (!result.isEmpty()) {
            request = 0;
            exportData = null;
            reply = "";
        }
        return result;
    }
}
