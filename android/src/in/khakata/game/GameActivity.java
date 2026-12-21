package in.khakata.game;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.res.AssetFileDescriptor;
import android.content.DialogInterface;
import android.webkit.ValueCallback;
import android.graphics.Color;
import android.net.Uri;
import android.os.Build;
import android.os.Bundle;
import android.os.PowerManager;
import android.view.View;
import android.view.WindowInsets;
import android.view.WindowInsetsController;
import android.webkit.RenderProcessGoneDetail;
import android.webkit.WebResourceError;
import android.webkit.WebResourceRequest;
import android.webkit.WebResourceResponse;
import android.webkit.WebSettings;
import android.webkit.WebView;
import android.webkit.WebViewClient;
import android.widget.Button;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.TextView;
import java.io.ByteArrayInputStream;
import java.io.FilterInputStream;
import java.io.EOFException;
import java.io.IOException;
import java.io.InputStream;
import java.util.HashMap;
import java.util.Locale;
import java.util.Map;

public final class GameActivity extends Activity {
    private static final String HOST = "appassets.androidplatform.net";
    private static final String INDEX = "https://"+HOST+"/index.html";
    private FrameLayout root;
    private WebView web;
    private boolean gameActive;
    private PowerManager power;
    private Object thermalListener;
    private boolean recoveringFromHeat;
    private static final String PREFS = "android-stability";

    @Override public void onCreate(Bundle state) {
        super.onCreate(state);
        root = new FrameLayout(this);
        root.setBackgroundColor(Color.rgb(9,17,29));
        setContentView(root);
        immersive();
        if (WebView.getCurrentWebViewPackage()==null) showRecovery("Update Android System WebView or Chrome, then retry.");
        else launch(getSharedPreferences(PREFS, MODE_PRIVATE).getBoolean("nextSafe",false));
    }

    private void immersive() {
        if (Build.VERSION.SDK_INT>=30) {
            WindowInsetsController c=getWindow().getInsetsController();
            if(c!=null){
                c.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
                c.hide(WindowInsets.Type.systemBars());
            }
        } else {
            getWindow().getDecorView().setSystemUiVisibility(View.SYSTEM_UI_FLAG_IMMERSIVE_STICKY|View.SYSTEM_UI_FLAG_FULLSCREEN|
                View.SYSTEM_UI_FLAG_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_FULLSCREEN|View.SYSTEM_UI_FLAG_LAYOUT_HIDE_NAVIGATION|View.SYSTEM_UI_FLAG_LAYOUT_STABLE);
        }
    }
    @Override public void onWindowFocusChanged(boolean focused){super.onWindowFocusChanged(focused);if(focused)immersive();}

    private void launch(boolean safe) {
        if(Build.VERSION.SDK_INT>=29){
            power=getSystemService(PowerManager.class);
            if(power!=null&&power.getCurrentThermalStatus()>=PowerManager.THERMAL_STATUS_SEVERE){
                pauseForHeat();
                return;
            }
            if(power!=null&&thermalListener==null){
                thermalListener=ThermalApi.register(this,power);
            }
        }
        recoveringFromHeat=false;
        destroyView();
        root.removeAllViews();
        WebView w=new WebView(this);
        web=w; gameActive=false;
        w.setBackgroundColor(Color.rgb(9,17,29));
        WebSettings s=w.getSettings();
        s.setJavaScriptEnabled(true);
        s.setDomStorageEnabled(true);
        s.setAllowFileAccess(false);
        s.setAllowContentAccess(false);
        s.setMixedContentMode(WebSettings.MIXED_CONTENT_NEVER_ALLOW);
        s.setSupportMultipleWindows(false);
        s.setJavaScriptCanOpenWindowsAutomatically(false);
        s.setMediaPlaybackRequiresUserGesture(true);
        s.setBuiltInZoomControls(false);
        s.setSupportZoom(false);
        w.setWebViewClient(new WebViewClient(){
            @Override public boolean shouldOverrideUrlLoading(WebView v, WebResourceRequest req){
                return !req.isForMainFrame() || !"index.html".equals(assetPath(req.getUrl()));
            }
            @Override public WebResourceResponse shouldInterceptRequest(WebView v, WebResourceRequest req){return serve(req);}
            @Override public void onPageFinished(WebView v,String url){if(v==web)gameActive=true;}
            @Override public void onReceivedError(WebView v,WebResourceRequest req,WebResourceError error){
                if(req.isForMainFrame()&&v==web)showRecovery("The game could not start. Try Mobile Safe.");
            }
            @Override public boolean onRenderProcessGone(WebView v,RenderProcessGoneDetail detail){
                if(v==web){
                    requireSafeOnNextLaunch();
                    showRecovery("The Android graphics process stopped. Restart in Mobile Safe.");
                }
                return true;
            }
        });
        root.addView(w,new FrameLayout.LayoutParams(-1,-1));
        w.loadUrl(INDEX+(safe?"?graphics=mobile-safe":""));
        immersive();
    }

    private void destroyView(){
        gameActive=false;
        if(web!=null){
            WebView old=web;web=null;
            root.removeView(old);
            old.destroy();
        }
    }
    @android.annotation.TargetApi(29)
    private static final class ThermalApi {
        static Object register(GameActivity activity,PowerManager power){
            PowerManager.OnThermalStatusChangedListener listener=new PowerManager.OnThermalStatusChangedListener(){
                @Override public void onThermalStatusChanged(int status){
                if(activity.isFinishing()||activity.isDestroyed())return;
                if(status>=PowerManager.THERMAL_STATUS_SEVERE&&activity.web!=null)activity.pauseForHeat();
                else if(status<PowerManager.THERMAL_STATUS_SEVERE&&activity.recoveringFromHeat){
                    activity.recoveringFromHeat=false;
                    activity.showRecovery("The phone has cooled. You can retry in Mobile Safe.");
                }
                }
            };
            power.addThermalStatusListener(activity.getMainExecutor(),listener);
            return listener;
        }
        static void remove(PowerManager power,Object listener){
            power.removeThermalStatusListener((PowerManager.OnThermalStatusChangedListener)listener);
        }
    }

    private void requireSafeOnNextLaunch(){
        getSharedPreferences(PREFS, MODE_PRIVATE).edit().putBoolean("nextSafe",true).apply();
    }
    private void pauseForHeat(){
        recoveringFromHeat=true;
        requireSafeOnNextLaunch();
        showRecovery("The phone reports high temperature. Let it cool before reopening the game.");
    }
    private void showRecovery(String reason){
        destroyView();root.removeAllViews();
        LinearLayout box=new LinearLayout(this);
        box.setOrientation(LinearLayout.VERTICAL);box.setGravity(android.view.Gravity.CENTER);
        TextView label=new TextView(this);label.setText("KHAKATA\n\n"+reason);
        label.setTextColor(Color.WHITE);label.setTextSize(18);label.setGravity(android.view.Gravity.CENTER);
        box.addView(label);Button button=new Button(this);button.setText(recoveringFromHeat?"Exit game":"Retry in Mobile Safe");box.addView(button);
        button.setOnClickListener(new View.OnClickListener(){
            @Override public void onClick(View v){if(recoveringFromHeat)finish();else if(WebView.getCurrentWebViewPackage()!=null)launch(true);}
        });
        root.addView(box,new FrameLayout.LayoutParams(-1,-1));
    }

    @Override public void onBackPressed(){
        if(web!=null&&gameActive){
            web.evaluateJavascript("(function(){if(!window.ready)return false;document.body.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',code:'Escape',bubbles:true,cancelable:true}));return true;})()", new ValueCallback<String>(){
                @Override public void onReceiveValue(String value){if(!"true".equals(value)&&!isFinishing())confirmExit();}
            });
        }else confirmExit();
    }
    private void confirmExit(){new AlertDialog.Builder(this).setTitle("Exit KHAKATA?")
        .setNegativeButton("Keep playing",null).setPositiveButton("Exit",new DialogInterface.OnClickListener(){
            @Override public void onClick(DialogInterface d,int w){finish();}
        }).show();}
    @Override protected void onPause(){if(web!=null){web.onPause();web.pauseTimers();}super.onPause();}
    @Override protected void onResume(){super.onResume();if(web!=null){web.resumeTimers();web.onResume();}immersive();}
    @Override protected void onDestroy(){
        if(Build.VERSION.SDK_INT>=29&&power!=null&&thermalListener!=null)ThermalApi.remove(power,thermalListener);
        destroyView();super.onDestroy();
    }

    static String assetPath(Uri u){
        if(!"https".equals(u.getScheme())||!HOST.equals(u.getEncodedAuthority()))return null;
        String path=u.getPath();
        if(path==null||!path.startsWith("/")||path.indexOf('\\')>=0)return null;
        String p=path.substring(1);
        if(!p.equals("index.html")&&!p.startsWith("assets/")&&!p.startsWith("src/"))return null;
        for(String part:p.split("/",-1))if(part.isEmpty()||part.equals(".")||part.equals(".."))return null;
        return p;
    }
    static String mime(String p){
        String ext=p.substring(p.lastIndexOf('.')+1).toLowerCase(Locale.ROOT);
        switch(ext){
            case "html":return "text/html";case "css":return "text/css";case "js":case "mjs":return "application/javascript";
            case "json":case "gltf":return "application/json";case "svg":return "image/svg+xml";case "png":return "image/png";
            case "jpg":case "jpeg":return "image/jpeg";case "webp":return "image/webp";case "avif":return "image/avif";case "gif":return "image/gif";
            case "ogg":return "audio/ogg";case "opus":return "audio/ogg";case "mp3":return "audio/mpeg";case "wav":return "audio/wav";
            case "mp4":return "video/mp4";case "webm":return "video/webm";case "woff2":return "font/woff2";case "wasm":return "application/wasm";
            default:return "application/octet-stream";
        }
    }
    private WebResourceResponse serve(WebResourceRequest req){
        String p=assetPath(req.getUrl());
        if(p==null||!"GET".equals(req.getMethod()))return error(403,"Forbidden",null);
        String type=mime(p),range=null;
        for(Map.Entry<String,String> h:req.getRequestHeaders().entrySet())if("range".equalsIgnoreCase(h.getKey()))range=h.getValue();
        if(range!=null&&(type.startsWith("audio/")||type.startsWith("video/")))return serveRange(p,type,range);
        try {
            return response(type,200,"OK",new HashMap<>(),getAssets().open("web/"+p));
        }catch(IOException e){return error(404,"Not Found",null);}
    }
    private WebResourceResponse serveRange(String p,String type,String range){
        try(AssetFileDescriptor fd=getAssets().openFd("web/"+p)){
            long length=fd.getLength();
            long[] offsets=MediaRange.parse(range,length);
            if(offsets==null)return error(416,"Range Not Satisfiable","bytes */"+length);
            long from=offsets[0],to=offsets[1];
            InputStream raw=getAssets().open("web/"+p);
            try{
                long remaining=from;
                while(remaining>0){long count=raw.skip(remaining);if(count<=0){if(raw.read()<0)throw new EOFException();count=1;}remaining-=count;}
                Map<String,String> headers=new HashMap<>();
                headers.put("Accept-Ranges","bytes");headers.put("Content-Range","bytes "+from+"-"+to+"/"+length);
                headers.put("Content-Length",String.valueOf(to-from+1));
                return response(type,206,"Partial Content",headers,new BoundedInput(raw,to-from+1));
            }catch(IOException e){raw.close();throw e;}
        }catch(IOException e){return error(404,"Not Found",null);}
    }
    private static WebResourceResponse response(String type,int code,String status,Map<String,String> headers,InputStream stream){
        headers.put("Cache-Control","no-store");headers.put("X-Content-Type-Options","nosniff");
        String charset=(type.startsWith("text/")||type.equals("application/javascript")||type.equals("application/json")||type.equals("image/svg+xml"))?"UTF-8":null;
        return new WebResourceResponse(type,charset,code,status,headers,stream);
    }
    private static WebResourceResponse error(int code,String status,String range){
        Map<String,String> headers=new HashMap<>();if(range!=null)headers.put("Content-Range",range);
        return response("text/plain",code,status,headers,new ByteArrayInputStream(new byte[0]));
    }
    private static final class BoundedInput extends FilterInputStream{
        long left;BoundedInput(InputStream in,long length){super(in);left=length;}
        @Override public int read() throws IOException{if(left<=0)return -1;int value=in.read();if(value>=0)left--;return value;}
        @Override public int read(byte[] data,int pos,int len) throws IOException{
            if(len==0)return 0;if(left<=0)return -1;int count=in.read(data,pos,(int)Math.min(len,left));if(count>0)left-=count;return count;
        }
        @Override public long skip(long n) throws IOException{if(n<=0)return 0;long skipped=in.skip(Math.min(n,left));left-=skipped;return skipped;}
        @Override public int available() throws IOException{return (int)Math.min(in.available(),left);}
    }
}
