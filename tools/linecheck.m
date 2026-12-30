#import <Foundation/Foundation.h>
#import <AudioUnit/AudioUnit.h>
#import <AudioToolbox/AudioToolbox.h>
#import <AVFoundation/AVFoundation.h>
#include <math.h>
#include <unistd.h>
static float samples[2][96000*12];

static AudioUnit au;
static int channels,calls,errors,first;
static long frames,actual;
static double energy[2],peak[2];
static float buf[32768];
static OSStatus cb(void*r,AudioUnitRenderActionFlags *f,const AudioTimeStamp*t,UInt32 b,UInt32 n,AudioBufferList*o){
 calls++;
 if(n>16384) { errors++;return noErr; }
 AudioBufferList a={1,{{channels,channels*n*4,buf}}};
 OSStatus ret=AudioUnitRender(au,f,t,1,n,&a);
 if(ret) { if(!errors)first=ret;errors++;return noErr; }
 frames+=n;
 unsigned count=MIN(a.mBuffers[0].mDataByteSize/4,channels*n);
 for(int j=0;j<count/channels && actual+j<sizeof(samples[0])/sizeof(float);++j)
  for(int ch=0;ch<channels;ch++) samples[ch][actual+j]=buf[j*channels+ch];
 actual+=count/channels;
 for(unsigned i=0;i<count;i++){double z=buf[i];int c=i%channels;energy[c]+=z*z;if (peak[c]<fabs(z))peak[c]=fabs(z);}
 return noErr;
}
static OSStatus query(AudioDeviceID d,UInt32 k,UInt32 s,UInt32 e,void*out,UInt32 n){AudioObjectPropertyAddress a={k,s,e};return AudioObjectGetPropertyData(d,&a,0,NULL,&n,out);}
#define CHECK(X) do {OSStatus ret=(X);if(ret){printf("%s ERR=%d\n",#X,(int)ret);return 1;}}while(0)
int main(int argc,char**argv){@autoreleasepool{
 setbuf(stdout,NULL);
 int auth=[AVCaptureDevice authorizationStatusForMediaType:AVMediaTypeAudio];
 printf("authorization=%d (3=granted)\n",auth);
 UInt32 g=kAudioObjectPropertyScopeGlobal,s=kAudioDevicePropertyScopeInput;
 AudioObjectPropertyAddress ad={kAudioHardwarePropertyDevices,g,0};
 UInt32 size=0; AudioDeviceID ids[128]={},def,dev=0;
 CHECK(AudioObjectGetPropertyDataSize(1,&ad,0,NULL,&size));if(size>sizeof(ids))return 1;
 CHECK(AudioObjectGetPropertyData(1,&ad,0,NULL,&size,ids));
 CHECK(query(1,kAudioHardwarePropertyDefaultInputDevice,g,0,&def,4));
 for(int i=0;i<size/4;i++){
  UInt32 tr=0;CFStringRef ref=NULL;
  if(query(ids[i],kAudioDevicePropertyTransportType,g,0,&tr,4)||tr!=kAudioDeviceTransportTypeBuiltIn)continue;
  if(query(ids[i],kAudioObjectPropertyName,g,0,&ref,sizeof(ref)))continue;
  NSString*name=CFBridgingRelease(ref);
  if(!([name containsString:@"线路输入"]||[name localizedCaseInsensitiveContainsString:@"line input"]||[name localizedCaseInsensitiveContainsString:@"line-in"]||[name localizedCaseInsensitiveContainsString:@"line in"]))continue;
  dev=ids[i];printf("mic=%s id=%u default=%d\n",name.UTF8String,dev,dev==def);
 }
 if(!dev)return 2;
 for(int i=0;i<3;i++){UInt32 m;Float32 vol;
  if(!query(dev,kAudioDevicePropertyMute,s,i,&m,4))printf("mute%d=%u ",i,m);
  if(!query(dev,kAudioDevicePropertyVolumeScalar,s,i,&vol,4))printf("vol%d=%.2f ",i,vol);}
 double rate=0;CHECK(query(dev,kAudioDevicePropertyNominalSampleRate,g,0,&rate,8));printf("native=%.0f\n",rate);
 if(auth==0){
  dispatch_semaphore_t done=dispatch_semaphore_create(0);
  [AVCaptureDevice requestAccessForMediaType:AVMediaTypeAudio completionHandler:^(BOOL ok){dispatch_semaphore_signal(done);}];
  if(dispatch_semaphore_wait(done,dispatch_time(DISPATCH_TIME_NOW,60LL*NSEC_PER_SEC)))return 3;
  auth=[AVCaptureDevice authorizationStatusForMediaType:AVMediaTypeAudio];
 }
 if(auth!=3)return 3;
 UInt32 outID=0,transport=0;
 CHECK(query(1,kAudioHardwarePropertyDefaultOutputDevice,g,0,&outID,4));
 CHECK(query(outID,kAudioDevicePropertyTransportType,g,0,&transport,4));
 if(transport!=kAudioDeviceTransportTypeBuiltIn || rate<16000 || rate>96000)return 5;

 int hz=rate; channels=2;
 AudioComponentDescription d={kAudioUnitType_Output,kAudioUnitSubType_HALOutput,0,0,0};
 CHECK(AudioComponentInstanceNew(AudioComponentFindNext(NULL,&d),&au));
 UInt32 en=1,dis=0;
 CHECK(AudioUnitSetProperty(au,kAudioOutputUnitProperty_EnableIO,kAudioUnitScope_Input,1,&en,4));
 CHECK(AudioUnitSetProperty(au,kAudioOutputUnitProperty_EnableIO,kAudioUnitScope_Output,0,&dis,4));
 CHECK(AudioUnitSetProperty(au,kAudioOutputUnitProperty_CurrentDevice,kAudioUnitScope_Global,0,&dev,4));
 AudioStreamBasicDescription fmt={hz,kAudioFormatLinearPCM,kAudioFormatFlagsNativeFloatPacked,4*channels,1,4*channels,channels,32,0};
 CHECK(AudioUnitSetProperty(au,kAudioUnitProperty_StreamFormat,kAudioUnitScope_Output,1,&fmt,sizeof(fmt)));
 AURenderCallbackStruct c={cb,NULL};
 CHECK(AudioUnitSetProperty(au,kAudioOutputUnitProperty_SetInputCallback,kAudioUnitScope_Global,0,&c,sizeof(c)));
 CHECK(AudioUnitInitialize(au));CHECK(AudioOutputUnitStart(au));
 puts("READY"); sleep(8);AudioOutputUnitStop(au);AudioUnitUninitialize(au);AudioComponentInstanceDispose(au);
 printf("hz=%d ch=%d calls=%d err=%d first=%d frames=%ld returned=%ld",hz,channels,calls,errors,first,frames,actual);
 for(int i=0;i<channels;i++)printf(" peak=%.6f rms=%.6f",peak[i],sqrt(energy[i]/MAX(actual,1)));puts("");
 if(!actual||actual>sizeof(samples[0])/sizeof(float))return 4;

 for(int ch=0;ch<2;ch++){
  printf("声道 %d",ch+1);
  for(int f=0;f<2;f++){
   int freq=f?988:740, w=hz/10;
   double signal=-160,noise=-160;
   for(int i=hz;i+w<=actual;i+=w){
    double a=0,b=0;
    for(int k=0;k<w;k++){double z=2*M_PI*freq*k/hz;a+=samples[ch][i+k]*sin(z);b+=samples[ch][i+k]*cos(z);}
    double db=20*log10(2*hypot(a,b)/w+1e-8);
    double t=i/(double)hz;
    if((!f&&t>=2&&t<3.4)||(f&&t>=5.8&&t<7.2)) signal=fmax(signal,db);
    if(t>=3.6&&t<5.5)noise=fmax(noise,db);
   }
   printf(" %dHz %.1f (背景 %.1f) ",freq,signal,noise);
  }puts("");
 }
 return errors?1:0;
}return 0;}
