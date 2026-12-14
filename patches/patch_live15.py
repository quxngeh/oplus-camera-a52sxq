from pathlib import Path

f = Path('sdk/smali/com/oplus/ocs/camera/consumer/ConsumerImpl$InnerCameraPictureCallbackAdapter$5.smali')
s = f.read_text()

C5 = 'Lcom/oplus/ocs/camera/consumer/ConsumerImpl$InnerCameraPictureCallbackAdapter$5;'
CI = 'Lcom/oplus/ocs/camera/common/util/CameraImage;'
AR = 'Lcom/oplus/ocs/camera/consumer/apsAdapter/adapter/ApsResult;'
ICAT = 'Lcom/oplus/ocs/camera/consumer/apsAdapter/adapter/ImageCategory$ImageItemInfo;'
MCAT = 'Lcom/oplus/ocs/camera/consumer/apsAdapter/adapter/ImageCategory$MetaItemInfo;'
PK = 'Lcom/oplus/ocs/camera/common/util/ParameterKeys;'
KEY = 'Lcom/oplus/ocs/camera/consumer/apsAdapter/adapter/ApsParameters$Key;'
BLD = 'Lcom/oplus/ocs/camera/appinterface/CameraPictureCallbackAdapter$PictureResult$Builder;'

# The live14 block: starts right after the setApsResult invoke inside run() and
# ends right before the :cond_3 label. Replace it with item-info construction.
start_anchor = f'''    invoke-virtual {{v0, v1}}, Lcom/oplus/ocs/camera/appinterface/CameraPictureCallbackAdapter$PictureResult$Builder;->setApsResult(Lcom/oplus/ocs/camera/consumer/apsAdapter/adapter/ApsResult;)Lcom/oplus/ocs/camera/appinterface/CameraPictureCallbackAdapter$PictureResult$Builder;

    iget-wide v2, v1, {AR}->mIdentity:J'''
assert s.count(start_anchor) == 1, f"start anchor count: {s.count(start_anchor)}"

end_anchor = '''    .line 3156
    :cond_3'''
assert s.count(end_anchor) == 1, f"end anchor count: {s.count(end_anchor)}"

i = s.index(start_anchor) + len(start_anchor)
j = s.index(end_anchor)
old_block = s[i:j]
assert 'KEY_IMAGE_CATEGORY_MERGE_IDENTITY' in old_block, "live14 block missing"

def img_getter(getter, key):
    return f'''
    iget-object v6, p0, {C5}->val$image:{CI}

    invoke-virtual {{v6}}, {CI}->{getter}()I

    move-result v6

    invoke-static {{v6}}, Ljava/lang/Integer;->valueOf(I)Ljava/lang/Integer;

    move-result-object v6

    sget-object v7, {PK}->{key}:{KEY}

    invoke-virtual {{v5, v7, v6}}, {ICAT}->setParameter({KEY}Ljava/lang/Object;)V
'''

new_block = f'''
    const-wide/16 v4, 0x0

    cmp-long v6, v2, v4

    if-lez v6, :cond_3

    invoke-static {{v2, v3}}, Ljava/lang/Long;->valueOf(J)Ljava/lang/Long;

    move-result-object v4

    new-instance v5, {ICAT}

    invoke-direct {{v5}}, {ICAT}-><init>()V

    sget-object v6, {PK}->KEY_TIME_STAMP:{KEY}

    invoke-virtual {{v5, v6, v4}}, {ICAT}->setParameter({KEY}Ljava/lang/Object;)V
{img_getter('getWidth', 'KEY_IMAGE_WIDTH')}
{img_getter('getHeight', 'KEY_IMAGE_HEIGHT')}
{img_getter('getFormat', 'KEY_IMAGE_FORMAT')}
    sget-object v6, Ljava/lang/Boolean;->FALSE:Ljava/lang/Boolean;

    sget-object v7, {PK}->KEY_BURST_SHOT:{KEY}

    invoke-virtual {{v5, v7, v6}}, {ICAT}->setParameter({KEY}Ljava/lang/Object;)V

    new-instance v6, {MCAT}

    invoke-direct {{v6}}, {MCAT}-><init>()V

    sget-object v7, {PK}->KEY_MERGE_IDENTITY:{KEY}

    invoke-virtual {{v6, v7, v4}}, {MCAT}->setParameter({KEY}Ljava/lang/Object;)V

    sget-object v7, {PK}->KEY_TIME_STAMP:{KEY}

    invoke-virtual {{v6, v7, v4}}, {MCAT}->setParameter({KEY}Ljava/lang/Object;)V

    invoke-virtual {{v0, v5, v6}}, {BLD}->setImageCategory({ICAT}{MCAT}){BLD}

'''
s = s[:i] + new_block + s[j:]

# raise .locals 6 -> 8 in run()V
m_anchor = '''.method public run()V
    .locals 6'''
assert s.count(m_anchor) == 1
s = s.replace(m_anchor, '''.method public run()V
    .locals 8''', 1)

f.write_text(s)
print("patched: item-info injection replacing live14 custom-param block")
