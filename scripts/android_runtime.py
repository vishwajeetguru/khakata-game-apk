"""Android-only adaptations of the locked V66 runtime. Fail on unexpected upstream bytes."""

def replace_once(source, old, new, tag):
    if source.count(old) != 1:
        raise ValueError(f"Android adaptation needs review: {tag}")
    return source.replace(old, new, 1)


_ANDROID_STYLE = b"""
<style id="kh-android-controls">
body.kh48Mobile dialog#khSettings.kh22AtlasMenu .kh22Desk button#khClose {
  min-block-size:44px; background:#f3ce84; color:#122833; border-color:#f8dea4;
}
body.kh48Mobile dialog#khSettings.kh22AtlasMenu .kh22Desk button#khClose *
  {color:inherit}
body.kh48Mobile dialog#khSettings.kh22AtlasMenu .kh22Desk button#khClose:focus-visible
  {outline:2px solid #fef2d1;outline-offset:3px}
body.kh48Mobile #khTouch #kh44FaceView[data-kh48-control] {
  min-width:44px;min-height:44px;pointer-events:auto;touch-action:none;
  padding:4px;font-size:10px;line-height:1.1;border-radius:50%;
}
</style>
"""


def android_runtime_bytes(path, data):
    patch = lambda before, after, label: replace_once(data, before, after, label)
    if path == "index.html":
        if b'id="kh-android-controls"' in data:
            raise ValueError("Android control styles already present")
        return patch(b"<body>", _ANDROID_STYLE + b"<body>", "Android control styles")
    if path == "src/game.js":
        return patch(b"[[.66,145000],[.78,176000],[.61,118000]][mode]",
                     b"[[.66,145000],[.96,270000],[.61,118000]][mode]", "High SDR ceiling")
    if path == "src/v48-mobile-layout.js":
        data = patch(b"wheel:['Emotes',28,73,0],eagleCall:",
                     b"wheel:['Emotes',28,73,0],faceView:['Face view',31,22,1],eagleCall:",
                     "customizable Face View position")
        return patch(b"'wheel','eagleCall','talk'", b"'wheel','faceView','eagleCall','talk'",
                     "Face View in on-foot layout editor")
    if path == "src/mobile.js":
        data = patch(b"""     function end(e){if(id===null||e&&e.pointerId!==id)return;const active=id;id=null;if(el.hasPointerCapture(active))el.releasePointerCapture(active);knob.style.removeProperty('--kx');knob.style.removeProperty('--ky');if(aim)look=[0,0];else{Object.assign(axes,{active:false,front:0,side:0});for(const k of movement)api.getKeys()[k]=false;}}
     el.onpointerdown=e=>{if(e.button!==0||id!==null)return;e.preventDefault();id=e.pointerId;el.setPointerCapture(id);move(e)};
     el.onpointermove=move;el.onpointerup=el.onpointercancel=el.onlostpointercapture=end;resets.push(()=>end());""",
        b"""     function end(e){
       if(id===null||(e&&e.pointerId!==id))return;
       const active=id;id=null;
       knob.style.removeProperty('--kx');knob.style.removeProperty('--ky');
       if(aim)look=[0,0];
       else{Object.assign(axes,{active:false,front:0,side:0});for(const key of movement)api.getKeys()[key]=false;}
       try{if(el.hasPointerCapture(active))el.releasePointerCapture(active);}catch{}
     }
     el.onpointerdown=e=>{
       if(e.button!==0||id!==null)return;
       e.preventDefault();id=e.pointerId;
       try{el.setPointerCapture(id);}catch{}
       move(e);
     };
     window.addEventListener('pointermove',move,true);
     for(const type of ['pointerup','pointercancel','lostpointercapture'])window.addEventListener(type,end,true);
     resets.push(()=>end());""", "pointer-specific input cleanup")
        data = patch(b"window.KHMobile.releaseControls=clear;window.KHMobileLayout?.mount(root);",
                     b"""const face=document.getElementById('kh44FaceView');
   if(face&&window.KHMobileLayout){face.dataset.extra='faceView';root.append(face);}
   window.KHMobile.releaseControls=clear;window.KHMobileLayout?.mount(root);""", "Face View placement")
        return patch(b"window.addEventListener('blur',clear);document.addEventListener",
                     b"window.addEventListener('blur',clear);window.addEventListener('pagehide',clear);document.addEventListener",
                     "page lifecycle cleanup")
    return data
