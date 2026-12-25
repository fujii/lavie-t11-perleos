/* SPDX-License-Identifier: GPL-2.0 */
/* goodix_ts_filter.h を PC 上で動かすテスト: make -C tests KERNEL=カーネルのソース */
#include <stdio.h>
#include <string.h>
#include <stdbool.h>
#include <stdint.h>
typedef uint32_t u32; typedef uint8_t u8; typedef long long ktime_t;
#define GOODIX_MAX_TOUCH 10
#define GOODIX_MAX_TP_KEY 4
enum{TS_NONE,TS_RELEASE,TS_TOUCH};
struct goodix_ts_coords{int status;unsigned int x,y,w,p;}; struct goodix_ts_key{int status,code;};
struct goodix_touch_data{int touch_num;struct goodix_ts_coords coords[10];struct goodix_ts_key keys[4];};
struct input_dev{int d;}; struct work_struct{int d;};
static ktime_t T; static ktime_t ktime_get(void){return T;}
#define ktime_ms_delta(a,b) ((a)-(b))
#define module_param(a,b,c)
#define DEFINE_MUTEX(x) int x
#define mutex_lock(x) (*(x))++
#define mutex_unlock(x) (*(x))--
#define max_t(t,a,b) ((t)(a)>(t)(b)?(t)(a):(t)(b))
#define swap(a,b) do{__typeof__(a) _t=a;a=b;b=_t;}while(0)
static ktime_t due=-1; static void (*wf)(struct work_struct*);
#define DECLARE_DELAYED_WORK(n,f) int n; static void n##_i(void){wf=f;}
#define cancel_delayed_work(w) (due=-1)
#define cancel_delayed_work_sync(w) (due=-1)
#define msecs_to_jiffies(m) (((m)+9)/10)
#define queue_delayed_work(q,w,j) (due=T+(j)*10)
struct input_dev*evdev_backdate_dev; ktime_t evdev_backdate_time; bool goodix_last_was_pen;
static char logb[4096]; static int act[10],sx[10],sy[10]; static ktime_t st[10]; static int downs,ups,taps,maxs;
static void __goodix_ts_report_finger(struct input_dev*d,struct goodix_touch_data*t){ ktime_t e=evdev_backdate_dev?evdev_backdate_time:T; int n=0;
 for(int i=0;i<10;i++){ if(t->coords[i].status==TS_TOUCH){n++; if(!act[i]){act[i]=1;downs++;st[i]=e;sx[i]=t->coords[i].x;sy[i]=t->coords[i].y;maxs=0;} int dx=(int)t->coords[i].x-sx[i],dy=(int)t->coords[i].y-sy[i]; if(dx*dx+dy*dy>16*16)maxs=1;}
  else if(t->coords[i].status==TS_RELEASE){ if(act[i]){act[i]=0;ups++; if(!maxs)taps++; sprintf(logb+strlen(logb)," up@%lld",e);} } }
 if(n!=t->touch_num)printf("BAD num\n"); }
#include "goodix_ts_filter.h"
static struct input_dev dev;
static void to(ktime_t t){ while(due>=0&&due<=t){T=due;due=-1;wf(0);} T=t;}
static void fr(ktime_t t,int n,int s0,int x0,int s1,int x1){to(t);struct goodix_touch_data d;memset(&d,0,sizeof d);d.touch_num=n; if(n>0){d.coords[s0]=(struct goodix_ts_coords){TS_TOUCH,x0,500,60,0};} if(n>1)d.coords[s1]=(struct goodix_ts_coords){TS_TOUCH,x1,500,60,0}; goodix_ts_report_finger(&dev,&d);}
static ktime_t B=1000; static int bad;
static void end(const char*n,int d,int tp){to(T+600);int a=0;for(int i=0;i<10;i++)a|=act[i]; int ok=downs==d&&ups==d&&taps==tp&&!a&&!filter_lock; bad+=!ok; printf("%s %-34s down=%d up=%d tap=%d%s\n",ok?"OK":"NG",n,downs,ups,taps,logb);downs=ups=taps=0;logb[0]=0;B=T+1000;goodix_last_was_pen=0;}
static void sw(ktime_t t,int s,int x,int dx,int n){for(int i=0;i<n;i++)fr(t+i*7,1,s,x+i*dx,0,0);}
int main(void){ filter_work_i();
 sw(B,0,500,0,10);fr(B+70,0,0,0,0,0);end("普通のタップ",1,1);
 sw(B,0,500,20,20);fr(B+140,0,0,0,0,0);end("普通のフリック",1,0);
 sw(B,0,500,0,4);fr(B+28,0,0,0,0,0);sw(B+43,0,520,20,20);fr(B+190,0,0,0,0,0);end("途切れ15ms→フリック",1,0);
 sw(B,0,500,20,10);fr(B+70,0,0,0,0,0);sw(B+130,0,900,20,10);fr(B+200,0,0,0,0,0);end("動作中に59ms途切れ",1,0);
 goodix_last_was_pen=1;sw(B,0,500,0,3);fr(B+21,0,0,0,0,0);sw(B+117,0,540,20,20);fr(B+260,0,0,0,0,0);end("ペン 97ms途切れ→フリック",1,0);
 sw(B,0,500,20,10);sw(B+70,1,700,20,10);fr(B+140,0,0,0,0,0);end("番号の付け替え 0→1",1,0);
 sw(B,0,500,20,10);sw(B+70,1,700,20,3);sw(B+91,0,760,20,10);fr(B+161,0,0,0,0,0);end("付け替え 0→1→0",1,0);
 sw(B,0,500,20,20);fr(B+140,0,0,0,0,0);sw(B+296,0,900,0,4);fr(B+325,0,0,0,0,0);end("フリック156ms後の断片を捨てる",1,0);
 sw(B,0,500,20,20);fr(B+140,0,0,0,0,0);sw(B+280,0,500,20,20);fr(B+420,0,0,0,0,0);end("連続フリック 間隔140ms",2,0);
 sw(B,0,500,20,20);fr(B+140,0,0,0,0,0);sw(B+700,0,900,0,8);fr(B+756,0,0,0,0,0);end("フリック後 普通のタップ",2,1);
 sw(B,0,500,0,8);fr(B+56,0,0,0,0,0);sw(B+140,0,502,0,8);fr(B+196,0,0,0,0,0);end("ダブルタップ 間隔84ms",2,2);
 goodix_last_was_pen=1;sw(B,0,500,0,8);fr(B+56,0,0,0,0,0);sw(B+130,0,660,0,8);fr(B+186,0,0,0,0,0);end("ペン 隣のキーを連打 74ms",2,2);
 sw(B,0,500,0,2);for(int i=0;i<20;i++)fr(B+14+i*7,2,0,500-i*5,1,900+i*5);fr(B+154,1,0,400,0,0);fr(B+161,0,0,0,0,0);end("2本指ピンチ",2,0);
 sw(B,0,500,20,5);sw(B+35,1,600,20,5);fr(B+70,2,0,300,1,700);fr(B+77,2,0,290,1,710);fr(B+84,0,0,0,0,0);end("付け替え後に2本目",2,0);
 sw(B,0,500,0,3);goodix_ts_filter_flush();end("画面オフ",1,1);
 printf("bad=%d\n",bad);return bad;}
