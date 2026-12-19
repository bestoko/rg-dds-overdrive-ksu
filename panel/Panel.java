package io.toko.ddsod;
import android.app.*;
import android.content.*;
import android.hardware.display.DisplayManager;
import android.os.Bundle;
import android.view.*;
import android.webkit.*;
import java.io.*;
import org.json.JSONObject;

public class Panel extends Activity {
    WebView top, bottom;
    Presentation second;
    String token, initial, snapshot;
    int seq;
    boolean registered;
    final BroadcastReceiver ack=new BroadcastReceiver(){
        public void onReceive(Context c,Intent i){
            if(token.equals(i.getStringExtra("token"))) js(top,"ack("+i.getIntExtra("n",0)+","+i.getBooleanExtra("ok",false)+")");
        }
    };
    void js(WebView view,String code){ if(view!=null&&!isFinishing())view.evaluateJavascript(code,null); }
    void fullscreen(Window w){
        w.addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        w.setDecorFitsSystemWindows(false);
        WindowInsetsController ic=w.getInsetsController();
        ic.setSystemBarsBehavior(WindowInsetsController.BEHAVIOR_SHOW_TRANSIENT_BARS_BY_SWIPE);
        ic.hide(WindowInsets.Type.systemBars());
    }
    @Override public void onCreate(Bundle b){
        super.onCreate(b);
        token=getIntent().getStringExtra("token");
        initial=getIntent().getStringExtra("initial");
        if(token==null||!token.matches("[a-f0-9]{32}")||initial==null||!initial.matches("[01] [0-9]{1,3} [0-9]{1,3} [01]")){finish();return;}
        Display display=getSystemService(DisplayManager.class).getDisplay(2);
        if(display==null){finish();return;}
        registerReceiver(ack,new IntentFilter("io.toko.ddsod.ACK"),Context.RECEIVER_EXPORTED);
        registered=true;
        second=new Presentation(this,display){
            @Override public boolean dispatchKeyEvent(KeyEvent e){return pad(e)||super.dispatchKeyEvent(e);}
            @Override public void onBackPressed(){key("B");}
        };
        second.setOnDismissListener(d->{if(!isFinishing())finish();});
        second.show();
        bottom=make(second.getContext(),false);
        second.setContentView(bottom);fullscreen(second.getWindow());
        top=make(this,true);setContentView(top);fullscreen(getWindow());
    }
    WebView make(Context c,boolean main){
        WebView v=new WebView(c);
        v.setBackgroundColor(0xff10151c);
        v.getSettings().setJavaScriptEnabled(true);
        v.getSettings().setBlockNetworkLoads(true);
        v.getSettings().setAllowFileAccess(false);
        v.addJavascriptInterface(new Object(){
            @JavascriptInterface public void ready(){runOnUiThread(()->{
                if(main)js(top,"init("+JSONObject.quote(initial)+")");
                else if(snapshot!=null)js(bottom,"render("+snapshot+")");
            });}
            @JavascriptInterface public void mirror(String json){
                if(!main)return;
                runOnUiThread(()->{snapshot=json;js(bottom,"render("+json+")");});
            }
            @JavascriptInterface public void input(String action){
                if(action.matches("[a-zA-Z0-9_-]{1,28}"))runOnUiThread(()->key(action));
            }
            @JavascriptInterface public int send(String cmd){
                if(!main||!cmd.matches("(save|set) [01] [0-9]{1,3} [0-9]{1,3} [01]"))return -1;
                int n=++seq;
                File tmp=new File(getFilesDir(),"temp");
                try(FileOutputStream f=new FileOutputStream(tmp)){
                    f.write((token+" "+n+" "+cmd+"\n").getBytes("UTF-8"));
                }catch(IOException e){return -1;}
                return tmp.renameTo(new File(getFilesDir(),"event"))?n:-1;
            }
            @JavascriptInterface public void close(){runOnUiThread(Panel.this::finish);}
        },"DDS");
        v.loadUrl("file:///android_asset/index.html#"+(main?"top":"bottom"));
        return v;
    }
    void key(String k){js(top,"handle("+JSONObject.quote(k)+")");}
    boolean pad(KeyEvent e){
        String k;
        switch(e.getKeyCode()){
            case KeyEvent.KEYCODE_BUTTON_START:k="guide";break;
            case KeyEvent.KEYCODE_BUTTON_Y: k="Y";break;
            case KeyEvent.KEYCODE_BUTTON_X: k="X";break;
            case KeyEvent.KEYCODE_BACK: case KeyEvent.KEYCODE_BUTTON_B: k="B";break;
            case KeyEvent.KEYCODE_DPAD_CENTER: case KeyEvent.KEYCODE_ENTER: case KeyEvent.KEYCODE_BUTTON_A:k="A";break;
            case KeyEvent.KEYCODE_DPAD_UP:k="up";break;
            case KeyEvent.KEYCODE_DPAD_DOWN:k="down";break;
            case KeyEvent.KEYCODE_DPAD_LEFT:k="left";break;
            case KeyEvent.KEYCODE_DPAD_RIGHT:k="right";break;
            case KeyEvent.KEYCODE_BUTTON_L1:k="slower";break;
            case KeyEvent.KEYCODE_BUTTON_R1:k="faster";break;
            default:return false;
        }
        if(e.getAction()==KeyEvent.ACTION_DOWN&&(e.getRepeatCount()==0||k.length()>1))key(k);
        return true;
    }
    @Override public boolean dispatchKeyEvent(KeyEvent e){return pad(e)||super.dispatchKeyEvent(e);}
    @Override public void onBackPressed(){key("B");}
    @Override public void onStop(){super.onStop();if(!isFinishing())finish();}
    @Override public void onDestroy(){
        if(registered){
            unregisterReceiver(ack);
            try(FileOutputStream f=openFileOutput("closed",MODE_PRIVATE)){f.write((token+"\n").getBytes("UTF-8"));}catch(IOException ignored){}
        }
        if(second!=null)second.dismiss();
        if(bottom!=null)bottom.destroy();
        if(top!=null)top.destroy();
        super.onDestroy();
    }
}
