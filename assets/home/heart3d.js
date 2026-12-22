/* 디토 겹하트 3D: 실제 입체 모델(heart-mesh.js)을 WebGL로 그린다. 라이브러리 없음.
   HEART3D(canvas) → { draw(자세) } 또는 null(WebGL이 없는 기기 → 그림 하트를 그대로 둔다)
   자세: ry, rx, rz(라디안) · sx, sy(크기) · tw(젤리 비틀림) · t(초, 속 빛 흐름) */
(function () {
  'use strict';
  var VS = 'attribute vec3 p,n;uniform mat3 R;uniform vec2 S;uniform vec2 V;uniform float D,tw,sd;uniform vec3 C;varying vec3 N,E,O,M;'
    + 'void main(){vec3 q=vec3(p.xy,p.z*sd)+C,m=vec3(n.xy,n.z*sd);float a=tw*q.y,c=cos(a),s=sin(a);mat3 T=mat3(c,0.,-s,0.,1.,0.,s,0.,c);'
    + 'q=R*(T*q)*vec3(S,S.x);N=R*(T*m)/vec3(S,S.x);E=vec3(q.xy,q.z-D);O=vec3(p.xy,p.z*sd)+C;M=normalize(m);gl_Position=vec4(q.x*D/V.x,q.y*D/V.y,(-q.z*.3)*(D-q.z),D-q.z);}';
  var FS = 'precision highp float;varying vec3 N,E,O,M;uniform float t;uniform mat3 R;uniform vec3 C;'
    + 'vec3 L(vec3 c){return c*c*(c*.3+.7);}'
    // 속 색: 앱 아이콘의 보라, 남보라, 분홍 세 빛
    + 'vec3 ink(vec3 o){vec2 q=o.xy;vec3 c=L(vec3(.922,.835,.988));'
    + 'float a=clamp(1.-length((q-vec2(-.22+.10*sin(t*.5),.36))/vec2(1.02,.72)),0.,1.),b=clamp(1.-length((q-vec2(-.86,-.26+.08*cos(t*.4)))/vec2(.98,.74)),0.,1.),d=clamp(1.-length((q-vec2(.86,-.24+.08*sin(t*.45)))/vec2(1.,.8)),0.,1.);'
    + 'c=mix(c,L(vec3(.667,.290,.957)),smoothstep(0.,.8,a)*.92);c=mix(c,L(vec3(.40,.333,.86)),smoothstep(0.,.75,b)*.88);c=mix(c,L(vec3(.98,.55,.87)),smoothstep(0.,.72,d)*.92);return c;}'
    // 스튜디오: 왼쪽 위 큰 창, 오른쪽 세로 조명, 뒤쪽 테두리 빛
    + 'float box(vec3 r,vec3 z,vec3 x,vec2 h,float s){float k=dot(r,z);if(k<=0.)return 0.;vec3 y=cross(z,x);vec2 q=abs(vec2(dot(r,x),dot(r,y))/k)-h;return 1.-smoothstep(-s,s,length(max(q,0.))+min(max(q.x,q.y),0.));}'
    + 'vec3 env(vec3 r){vec3 c=mix(L(vec3(.86,.74,.96)),L(vec3(.99,.97,1.)),smoothstep(-.7,.9,r.y));vec3 z=normalize(vec3(-.62,.80,.50));c+=vec3(2.1)*box(r,z,normalize(cross(vec3(0.,1.,0.),z)),vec2(.30,.17),.11);'
    + 'z=normalize(vec3(.95,.12,.42));c+=vec3(.85,.80,.9)*box(r,z,normalize(cross(vec3(0.,1.,0.),z)),vec2(.06,.50),.13);return c;}'
    + 'void main(){vec3 n=normalize(N),v=normalize(-E);float nv=max(dot(n,v),0.),f=pow(1.-nv,5.);'
    // 젤리 속: 눈길이 표면에서 꺾여 뒤쪽 색을 비춘다
    + 'vec3 rf=refract(-v,n,.72),ob=O+(rf*R)*(.10+.42*nv);vec3 a=mix(ink(O),ink(ob),.6);'
    + 'vec3 l=normalize(vec3(-.5,.8,.6));float w=dot(n,l),wr=clamp((w+.55)/1.55,0.,1.);'
    + 'vec3 c=a*mix(vec3(.40,.34,.60),vec3(1.12),wr);'
    + 'float th=pow(clamp(dot(n,normalize(vec3(.45,-.75,.35))),0.,1.),1.6);c+=a*vec3(1.,.72,.95)*th*.42;'                       // 빛이 통과해 반대쪽이 밝아진다
    + 'c+=mix(a,vec3(1.,.86,1.),.55)*pow(1.-nv,2.6)*(.16+.26*(1.-wr));'                                                                    // 얇은 가장자리
    + 'vec3 od=vec3(-C.x,O.y*.55+.02,-C.z)-O;float ol=length(od),oc=clamp(dot(normalize(M),od/ol)*.75+.25,0.,1.)*clamp(.38/(ol*ol),0.,1.);c*=mix(vec3(1.),vec3(.60,.42,.78),clamp(oc,0.,1.));'   // 옆 하트가 드리우는 그늘
    + 'vec3 r=reflect(-v,n);c=mix(c,env(r),.045+.62*f)+max(env(r)-1.,0.)*.42;'
    + 'c=c/(1.+max(max(c.r,max(c.g,c.b))-.9,0.)*.55);gl_FragColor=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.);}';
  window.HEART3D = function (cv) {
    var g = cv.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true }), M = window.HEART_MESH; if (!g || !M) return null;
    function sh(k, s) { var o = g.createShader(k); g.shaderSource(o, s); g.compileShader(o); if (!g.getShaderParameter(o, g.COMPILE_STATUS) && !g.isContextLost()) console.error(g.getShaderInfoLog(o)); return o; }
    var P, U = {}, cnt, A = M.a, Q = M.r + 1;
    function make() {
      P = g.createProgram(); g.attachShader(P, sh(g.VERTEX_SHADER, VS)); g.attachShader(P, sh(g.FRAGMENT_SHADER, FS)); g.linkProgram(P); if (!g.getProgramParameter(P, g.LINK_STATUS)) return false; g.useProgram(P);
      var s = atob(M.d), b = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
      g.bindBuffer(g.ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ARRAY_BUFFER, b, g.STATIC_DRAW);
      ['p', 'n'].forEach(function (k, j) { var a = g.getAttribLocation(P, k); g.enableVertexAttribArray(a); g.vertexAttribPointer(a, 3, g.SHORT, true, 12, j * 6); });
      var x = []; for (var r = 0; r < Q - 1; r++) for (var c = 0; c < A; c++) { var d = (c + 1) % A, p = r * A; x.push(p + c, p + A + c, p + d, p + d, p + A + c, p + A + d); }
      cnt = x.length; g.bindBuffer(g.ELEMENT_ARRAY_BUFFER, g.createBuffer()); g.bufferData(g.ELEMENT_ARRAY_BUFFER, new Uint16Array(x), g.STATIC_DRAW);
      ['R', 'S', 'V', 'D', 'tw', 'sd', 't', 'C'].forEach(function (k) { U[k] = g.getUniformLocation(P, k); }); g.enable(g.DEPTH_TEST); return true;
    }
    if (!make()) return null;
    cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); }); cv.addEventListener('webglcontextrestored', make);
    return { draw: function (o) {
      if (g.isContextLost()) return;
      var d = Math.min(2, window.devicePixelRatio || 1), w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d); if (!w || !h) return;
      if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } g.viewport(0, 0, w, h); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT);
      var a = Math.cos(o.ry || 0), b = Math.sin(o.ry || 0), c = Math.cos(o.rx || 0), s = Math.sin(o.rx || 0), e = Math.cos(o.rz || 0), f = Math.sin(o.rz || 0);
      // Rz * Rx * Ry (열 우선)
      g.uniformMatrix3fv(U.R, false, [e * a - f * s * b, f * a + e * s * b, -c * b, -f * c, e * c, s, e * b + f * s * a, f * b - e * s * a, c * a]);
      var pad = o.pad || 1.5; g.uniform2f(U.S, o.sx || 1, o.sy || 1); g.uniform2f(U.V, pad, pad * h / w); g.uniform1f(U.D, 4.6); g.uniform1f(U.tw, o.tw || 0); g.uniform1f(U.t, o.t || 0);
      [[-.3064, .13], [.3064, -.13]].forEach(function (k) { g.uniform3f(U.C, k[0], 0, k[1]); [1, -1].forEach(function (z) { g.uniform1f(U.sd, z); g.drawElements(g.TRIANGLES, cnt, g.UNSIGNED_SHORT, 0); }); });
    } };
  };
})();
