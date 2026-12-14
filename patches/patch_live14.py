from pathlib import Path

# --- Edit 1: 0.5x ultrawide vendor-tag detection in ApsUtils ---
f = Path('sdk/smali/com/oplus/ocs/camera/consumer/apsAdapter/adapter/ApsUtils.smali')
s = f.read_text()
anchor = '''.method public static getVendorTagConfig(Ljava/lang/String;)Ljava/lang/String;
    .locals 1

    .line 349
    sget-object v0,'''
already1 = "cond_a52_uw_0" in s
assert already1 or s.count(anchor) == 1, "ApsUtils anchor"
IC = 'Lcom/oplus/ocs/camera/consumer/apsAdapter/adapter/ApsUtils;'
overrides = [
    ("com.oplus.ultrawide.support", "1"),
    ("com.oplus.feature.ultra.wide.angle.support", "1"),
    ("com.oplus.feature.none.sat.rear.mode", "common,commonVideo,professional,night,fastVideo"),
    ("com.oplus.ultar.wide.zoom.point.value", "0.5"),
    ("com.oplus.sat.ultrawide.zoom.range", "0.5,1.0"),
    ("com.oplus.sat.use.hal", "0"),
]
inj = ""
for idx, (key, val) in enumerate(overrides):
    inj += f'''
    const-string v1, "{key}"

    invoke-virtual {{p0, v1}}, Ljava/lang/String;->equals(Ljava/lang/Object;)Z

    move-result v1

    if-eqz v1, :cond_a52_uw_{idx}

    const-string v0, "{val}"

    return-object v0

    :cond_a52_uw_{idx}
'''
new = '''.method public static getVendorTagConfig(Ljava/lang/String;)Ljava/lang/String;
    .locals 2

    .line 349
''' + inj + '''    sget-object v0,'''
if not already1:
    s = s.replace(anchor, new, 1)
    f.write_text(s)
    print("ApsUtils patched")
else:
    print("ApsUtils already patched")

# --- Edit 2: MediaStore JPEG save fix in InnerCameraPictureCallbackAdapter$5 ---
f = Path('sdk/smali/com/oplus/ocs/camera/consumer/ConsumerImpl$InnerCameraPictureCallbackAdapter$5.smali')
s = f.read_text()
import re as _re
_m = _re.search(r"\.method public run\(\)V\n.*?^\.end method", s, _re.S | _re.M)
assert _m, "run()V not found"
_body = _m.group(0)
assert '.locals 4' in _body or '.locals 6' in _body
_body = _body.replace('.locals 4', '.locals 6', 1)
B = 'Lcom/oplus/ocs/camera/appinterface/CameraPictureCallbackAdapter$PictureResult$Builder;'
A = 'Lcom/oplus/ocs/camera/consumer/apsAdapter/adapter/ApsResult;'
K = 'Lcom/oplus/ocs/camera/common/parameter/apsadapter/ApsImageCategoryParameter;'
KB = 'Lcom/oplus/ocs/camera/common/parameter/apsadapter/ApsBaseParameter$Key;'
anchor = ('    .line 3151\n    invoke-virtual {v0, v1}, ' + B + '->setApsResult(' + A + ')' + B + '\n')
already2 = "KEY_IMAGE_CATEGORY_MERGE_IDENTITY" in _body
assert already2 or _body.count(anchor) == 1, "setApsResult anchor count in run()V=%d" % _body.count(anchor)
inj = anchor + '''
    iget-wide v2, v1, ''' + A + '''->mIdentity:J

    const-wide/16 v4, 0x0

    cmp-long v1, v2, v4

    if-lez v1, :cond_3

    invoke-static {v2, v3}, Ljava/lang/Long;->valueOf(J)Ljava/lang/Long;

    move-result-object v1

    sget-object v2, ''' + K + '''->KEY_IMAGE_CATEGORY_IS_VALID:''' + KB + '''

    sget-object v3, Ljava/lang/Boolean;->TRUE:Ljava/lang/Boolean;

    invoke-virtual {v0, v2, v3}, ''' + B + '''->set(''' + KB + '''Ljava/lang/Object;)''' + B + '''

    sget-object v2, ''' + K + '''->KEY_IMAGE_CATEGORY_MERGE_IDENTITY:''' + KB + '''

    invoke-virtual {v0, v2, v1}, ''' + B + '''->set(''' + KB + '''Ljava/lang/Object;)''' + B + '''

    sget-object v2, ''' + K + '''->KEY_IMAGE_CATEGORY_IMAGE_TIME_STAMP:''' + KB + '''

    invoke-virtual {v0, v2, v1}, ''' + B + '''->set(''' + KB + '''Ljava/lang/Object;)''' + B + '''

    sget-object v2, ''' + K + '''->KEY_IMAGE_CATEGORY_META_TIME_STAMP:''' + KB + '''

    invoke-virtual {v0, v2, v1}, ''' + B + '''->set(''' + KB + '''Ljava/lang/Object;)''' + B + '''
'''
if not already2:
    if ".locals 6" not in _body:
        raise SystemExit("locals rewrite missing")
    _body = _body.replace(anchor, inj, 1)
    s = s[:_m.start()] + _body + s[_m.end():]
    f.write_text(s)
    print("CallbackAdapter$5 patched")
else:
    print("CallbackAdapter$5 already patched")
