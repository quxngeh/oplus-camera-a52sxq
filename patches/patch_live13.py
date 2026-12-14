from pathlib import Path
f=Path('sdk/smali/com/oplus/ocs/camera/consumer/ConsumerImpl.smali')
s=f.read_text()
c='Lcom/oplus/ocs/camera/consumer/ConsumerImpl;'
i='Lcom/oplus/ocs/camera/common/util/CameraImage;'
a='Lcom/oplus/ocs/camera/consumer/apsAdapter/adapter/ApsResult;'
target='    const/4 v2, 0x0\n\n    invoke-virtual {p0, v1, v2}, '+c+'->onApsJpegArrived'
assert s.count(target)==1
s=s.replace(target,'    invoke-static {v1}, '+c+'->directResult('+i+')'+a+'\n    move-result-object v2\n\n'+target.split('\n\n')[1])
s+=f'''
.method private static directResult({i}){a}
    .locals 4
    new-instance v0, {a}
    invoke-direct {{v0}}, {a}-><init>()V
    invoke-virtual {{p0}}, {i}->getTimestamp()J
    move-result-wide v1
    iput-wide v1, v0, {a}->mIdentity:J
    invoke-virtual {{p0}}, {i}->getImage()[B
    move-result-object v1
    if-eqz v1, :dimensions
    array-length v1, v1
    int-to-long v2, v1
    iput-wide v2, v0, {a}->mDataSize:J
    invoke-static {{v1}}, Ljava/lang/Integer;->toString(I)Ljava/lang/String;
    move-result-object v1
    const-string v2, "A52JpegBytes"
    invoke-static {{v2, v1}}, Landroid/util/Log;->i(Ljava/lang/String;Ljava/lang/String;)I
    :dimensions
    invoke-virtual {{p0}}, {i}->getWidth()I
    move-result v1
    iput v1, v0, {a}->mWidth:I
    iput v1, v0, {a}->mImageWidth:I
    invoke-virtual {{p0}}, {i}->getHeight()I
    move-result v1
    iput v1, v0, {a}->mHeight:I
    iput v1, v0, {a}->mImageHeight:I
    const/16 v1, 0x100
    iput v1, v0, {a}->mBufferType:I
    const/4 v1, 0x1
    iput v1, v0, {a}->mOutputPictureCount:I
    return-object v0
.end method
'''
f.write_text(s)
