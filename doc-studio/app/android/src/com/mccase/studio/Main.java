package com.mccase.studio;
import android.app.Activity;import android.content.*;import android.content.pm.*;import android.graphics.*;import android.net.Uri;import android.os.*;import android.view.*;import android.widget.Toast;
/** Opening scene and one button. The studio itself runs in the phone's browser, where the Claude sign-in is kept safe. */
public class Main extends Activity{
  static final String URL="https://claude.ai/artifact/R1Z7FhdFGRf3j797NWvWjt";
  final Handler h=new Handler(Looper.getMainLooper());final Runnable go=new Go();
  class Go implements Runnable{public void run(){open();}}
  protected void onCreate(Bundle b){super.onCreate(b);setContentView(new Hill(this));if(b==null)h.postDelayed(go,1500);}
  protected void onPause(){super.onPause();h.removeCallbacks(go);}
  void open(){
    Uri u=Uri.parse(URL);Intent i=new Intent(Intent.ACTION_VIEW,u);Bundle x=new Bundle();x.putBinder("android.support.customtabs.extra.SESSION",null);i.putExtras(x);
    i.putExtra("android.support.customtabs.extra.TOOLBAR_COLOR",0xFF101A3A);i.putExtra("android.support.customtabs.extra.TITLE_VISIBILITY",1);
    for(String p:new String[]{"com.android.chrome","com.microsoft.emmx","com.sec.android.app.sbrowser","com.brave.browser"})
      if(getPackageManager().resolveService(new Intent("android.support.customtabs.action.CustomTabsService").setPackage(p),0)!=null){i.setPackage(p);break;}
    try{startActivity(i);}catch(ActivityNotFoundException e){i.setPackage(null);try{startActivity(i);}catch(ActivityNotFoundException f){Toast.makeText(this,"Install a browser such as Chrome first",Toast.LENGTH_LONG).show();}}
  }
  class Hill extends View{
    final Paint p=new Paint(Paint.ANTI_ALIAS_FLAG);final long t0=SystemClock.uptimeMillis();final RectF btn=new RectF();final int[] H={2,3,2,4,3,6,4,8,5,3,4,2};boolean down;
    Hill(Context c){super(c);setContentDescription("Open the studio");setFocusable(true);}
    protected void onDraw(Canvas c){
      float w=getWidth(),hh=getHeight(),d=getResources().getDisplayMetrics().density,t=(SystemClock.uptimeMillis()-t0)/1000f,b=w/H.length;
      p.setShader(new LinearGradient(0,0,0,hh,0xFF101A3A,0xFF2A3D78,Shader.TileMode.CLAMP));c.drawRect(0,0,w,hh,p);p.setShader(null);
      for(int i=0;i<H.length;i++)for(int j=0;j<H[i];j++){float q=Math.max(0,Math.min(1,(t-.05f*i-.03f*j)/.45f));q=1-(1-q)*(1-q)*(1-q);float y=hh-(j+1)*b-(1-q)*hh;p.setColor(j==H[i]-1?0xFF4B8A30:((i*7+j*3)%5==0?0xFF6B4D35:0xFF5A3F2A));c.drawRect(i*b,y,(i+1)*b+1,y+b+1,p);}
      p.setTextAlign(Paint.Align.CENTER);p.setTypeface(Typeface.create("sans-serif-black",Typeface.NORMAL));p.setColor(0xFFF6EDE2);p.setTextSize(Math.min(40*d,w/9));c.drawText("MC Case studio",w/2,hh*.24f,p);
      float bw=Math.min(w-48*d,300*d),y=hh*.24f+48*d;btn.set((w-bw)/2,y,(w+bw)/2,y+60*d);p.setColor(down?0xFF4F8F33:0xFF6CB84A);c.drawRect(btn,p);p.setColor(0x33000000);if(!down)c.drawRect(btn.left,btn.bottom-6*d,btn.right,btn.bottom,p);
      p.setColor(0xFF0F1A08);p.setTextSize(20*d);c.drawText("Open",w/2,btn.centerY()+6*d,p);if(t<2)postInvalidateOnAnimation();
    }
    public boolean onTouchEvent(MotionEvent e){boolean in=btn.contains(e.getX(),e.getY());if(e.getAction()==0&&in)down=true;else if(e.getAction()==1){if(down&&in)performClick();down=false;}else if(e.getAction()==3)down=false;invalidate();return true;}
    public boolean performClick(){super.performClick();h.removeCallbacks(go);open();return true;}
  }
}
