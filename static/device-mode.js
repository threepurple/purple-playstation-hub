(function(root,factory){
  const api=factory();
  if(typeof module!=="undefined"&&module.exports)module.exports=api;
  root.PPHDeviceMode=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
  function detect(env={}){
    const params=new URLSearchParams(env.search||"");
    const requested=params.get("mode");
    if(requested==="controller")return{device:"phone",mode:"controller",reason:"url"};
    if(requested==="console")return{device:"console",mode:"console",reason:"url"};

    const ua=String(env.userAgent||"");
    const touch=Number(env.maxTouchPoints||0)>0||env.coarsePointer===true;
    const width=Number(env.screenWidth||env.innerWidth||0);
    const height=Number(env.screenHeight||env.innerHeight||0);
    const shortest=width&&height?Math.min(width,height):0;
    const namedMobile=/(iPhone|iPod|iPad|IEMobile|Windows Phone|BlackBerry|Opera Mini|Mobile)/i.test(ua);
    const androidPhone=/Android/i.test(ua)&&(/Mobile/i.test(ua)||(touch&&shortest>0&&shortest<=900));
    const compactTouch=touch&&shortest>0&&shortest<=900;
    const phone=env.userAgentDataMobile===true||namedMobile||androidPhone||compactTouch;
    return{device:phone?"phone":"console",mode:phone?"controller":"console",reason:env.userAgentDataMobile===true?"ua-data":namedMobile||androidPhone?"user-agent":compactTouch?"compact-touch":"desktop-or-tv"};
  }
  return{detect};
});
