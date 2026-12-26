package com.mccase.studio;
import android.app.Activity;import android.content.*;import android.net.Uri;import android.os.*;import android.util.Base64;import android.webkit.*;import java.io.*;import java.net.*;import java.util.Arrays;import javax.crypto.Cipher;import javax.crypto.spec.*;
/** The studio without a sign-in: the page is inside the app, the numbers come as one encrypted file. */
public class Main extends Activity{
  static final String SRC="https://raw.githubusercontent.com/mroudani-cyber/claud/claude/ecstatic-maxwell-fvpfk0/doc-studio/app/data.bin",PAGE="file:///android_asset/index.html";
  final Handler h=new Handler(Looper.getMainLooper());WebView w;String shown="";boolean ready;long last;
  protected void onCreate(Bundle b){super.onCreate(b);w=new WebView(this);w.setBackgroundColor(0xFF101A3A);WebSettings s=w.getSettings();s.setJavaScriptEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);w.setWebViewClient(new Client());setContentView(w);w.loadUrl(PAGE);}
  protected void onResume(){super.onResume();if(SystemClock.elapsedRealtime()-last>60000||last==0){last=SystemClock.elapsedRealtime();new Thread(new Load()).start();}}
  public void onBackPressed(){if(w.canGoBack())w.goBack();else super.onBackPressed();}
  protected void onDestroy(){w.destroy();super.onDestroy();}
  class Client extends WebViewClient{
    public void onPageFinished(WebView v,String u){ready=true;show(getPreferences(0).getString("d",""));}
    @SuppressWarnings("deprecation") public boolean shouldOverrideUrlLoading(WebView v,String u){if(u.startsWith("https://"))try{startActivity(new Intent(Intent.ACTION_VIEW,Uri.parse(u)));}catch(ActivityNotFoundException e){}return true;}
  }
  void show(String d){if(ready&&d.length()>0&&!d.equals(shown)){boolean first=shown.length()==0;shown=d;if(first)w.evaluateJavascript("window.__data("+d.replace("\u2028","").replace("\u2029","")+")",null);else{shown="";ready=false;w.reload();}}}
  class Show implements Runnable{final String d;Show(String d){this.d=d;}public void run(){getPreferences(0).edit().putString("d",d).apply();show(d);}}
  class Load implements Runnable{public void run(){for(int k=0;k<4;k++)try{
    HttpURLConnection c=(HttpURLConnection)new URL(SRC+"?t="+System.currentTimeMillis()/60000).openConnection();c.setConnectTimeout(10000);c.setReadTimeout(15000);c.setUseCaches(false);
    ByteArrayOutputStream o=new ByteArrayOutputStream();try(InputStream i=c.getInputStream()){byte[] b=new byte[8192];int n;while((n=i.read(b))>0)o.write(b,0,n);}
    byte[] a=Base64.decode(o.toString("UTF-8").trim(),Base64.DEFAULT),key=new byte[32];String x=Key.K;for(int i=0;i<32;i++)key[i]=(byte)Integer.parseInt(x.substring(i*2,i*2+2),16);
    Cipher q=Cipher.getInstance("AES/GCM/NoPadding");q.init(Cipher.DECRYPT_MODE,new SecretKeySpec(key,"AES"),new GCMParameterSpec(128,Arrays.copyOf(a,12)));h.post(new Show(new String(q.doFinal(a,12,a.length-12),"UTF-8")));return;
  }catch(Exception e){try{Thread.sleep(4000);}catch(InterruptedException f){return;}}}}
}
