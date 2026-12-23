/* 디토 겹하트 3D: 실제 입체 모델(heart-mesh.js)을 WebGL로 그린다. 라이브러리 없음.
   HEART3D(canvas) → { draw(자세) } 또는 null(WebGL이 없는 기기 → 그림 하트를 그대로 둔다)
   자세: ry, rx, rz(라디안), sx, sy(크기), tw(젤리 비틀림), t(초, 속 액체 흐름), ink(색 네 개) */
(function () {
  'use strict';
  var VS = 'attribute vec3 p,n;uniform mat3 R;uniform vec2 S;uniform vec2 V;uniform float D,tw,sd;varying vec3 N,E,O;'
    + 'void main(){vec3 q=vec3(p.xy,p.z*sd),m=vec3(n.xy,n.z*sd);float a=tw*q.y,c=cos(a),s=sin(a);mat3 T=mat3(c,0.,-s,0.,1.,0.,s,0.,c);'
    + 'q=R*(T*q)*vec3(S,S.x);N=R*(T*m)/vec3(S,S.x);E=vec3(q.xy,q.z-D);O=vec3(p.xy,p.z*sd);gl_Position=vec4(q.x*D/V.x,q.y*D/V.y,(-q.z*.3)*(D-q.z),D-q.z);}';
  var FS = 'precision highp float;varying vec3 N,E,O;uniform float t;uniform mat3 R;uniform vec3 cA,cB,cC,cG,eA,eB,eC,eG;uniform float lv;'
    // 속 액체: 바탕 위에서 세 색이 천천히 흐르며 섞인다 (자리는 앱 아이콘의 fluid 그대로)
    + 'vec3 ink(vec3 o){float k=smoothstep(-.05,.05,lv*1.6-.8-o.y-.07*sin(o.x*3.2+t*2.4));vec3 A=mix(eA,cA,k),B=mix(eB,cB,k),C=mix(eC,cC,k),G=mix(eG,cG,k);vec2 q=o.xy+o.z*vec2(.10,-.08);q+=.10*vec2(sin(q.y*3.1+t*.55),cos(q.x*2.7+t*.47));q+=.05*vec2(cos(q.y*5.3-t*.4+o.z*2.),sin(q.x*4.9+t*.5));'
    + 'float a=length((q-vec2(-.20+.08*sin(t*.5),.34))/vec2(1.05,.80)),b=length((q-vec2(-.84,-.28+.06*cos(t*.4)))/vec2(1.05,.84)),d=length((q-vec2(.84,-.26+.06*sin(t*.45)))/vec2(1.08,.90));'
    + 'vec3 c=G;c=mix(c,A,exp(-a*a*2.1)*.96);c=mix(c,B,exp(-b*b*2.3)*.92);c=mix(c,C,exp(-d*d*2.3)*.94);return c;}'
    + 'float lobe(vec3 r,vec3 z,float k){return exp((dot(r,normalize(z))-1.)*k);}'
    + 'void main(){vec3 n=normalize(N),v=normalize(-E);float nv=clamp(dot(n,v),0.,1.),f=pow(1.-nv,5.);'
    // 눈길이 겉면에서 꺾여 속을 지난다: 앞쪽과 깊은 쪽 액체를 함께 본다
    + 'vec3 rf=refract(-v,n,.72)*R,a=ink(O)*.45+ink(O+rf*(.12+.30*nv))*.55;'
    + 'vec3 l=normalize(vec3(-.42,.80,.62));float w=dot(n,l),wr=smoothstep(-.75,1.,w);'
    + 'vec3 dk=a*a*vec3(.72,.66,.80)+a*.10,c=mix(dk,a*1.10,wr);'                                                  // 그늘은 검정이 아니라 더 진한 같은 색
    + 'c+=a*pow(clamp(dot(n,normalize(vec3(.35,-.80,.30))),0.,1.),2.)*.34;'                                       // 바닥 쪽으로 빠져나온 빛
    + 'float rm=smoothstep(.62,.12,nv);c=mix(c,mix(a,vec3(1.),.62),rm*(.26+.30*smoothstep(-.6,.6,n.y)));'         // 투명한 겉껍질
    + 'vec3 r=reflect(-v,n);float hi=lobe(r,vec3(-.62,.86,.50),34.)*.95+lobe(r,vec3(-.50,.90,.60),6.)*.30+lobe(r,vec3(.92,.62,.30),30.)*.42+lobe(r,vec3(.9,-.35,.35),12.)*.10;'
    + 'c=1.-(1.-clamp(c,0.,1.))*(1.-clamp(hi+f*.35*(.5+.5*r.y),0.,1.));gl_FragColor=vec4(pow(c,vec3(1./2.2)),1.);}';
  var lin = function (h) { var n = parseInt(h.slice(1), 16); return [n >> 16 & 255, n >> 8 & 255, n & 255].map(function (x) { return Math.pow(x / 255, 2.2); }); };
  window.HEART3D_INK = function (p) { return p.map(lin); };   // [가운데, 왼쪽, 오른쪽, 바탕] 색
  var BASE = HEART3D_INK(['#AA4AF4', '#6655D2', '#FA97E2', '#EBD5FC']);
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
      ['R', 'S', 'V', 'D', 'tw', 'sd', 't', 'cA', 'cB', 'cC', 'cG', 'eA', 'eB', 'eC', 'eG', 'lv'].forEach(function (k) { U[k] = g.getUniformLocation(P, k); }); g.enable(g.DEPTH_TEST); return true;
    }
    if (!make()) return null;
    cv.addEventListener('webglcontextlost', function (e) { e.preventDefault(); }); cv.addEventListener('webglcontextrestored', make);
    return { draw: function (o) {
      if (g.isContextLost()) return;
      var d = Math.min(2, window.devicePixelRatio || 1), w = o.w || Math.round(cv.clientWidth * d), h = o.h || Math.round(cv.clientHeight * d), k = o.ink || BASE; if (!w || !h) return;
      if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; } g.viewport(0, 0, w, h); g.clearColor(0, 0, 0, 0); g.clear(g.COLOR_BUFFER_BIT | g.DEPTH_BUFFER_BIT);
      var a = Math.cos(o.ry || 0), b = Math.sin(o.ry || 0), c = Math.cos(o.rx || 0), s = Math.sin(o.rx || 0), e = Math.cos(o.rz || 0), f = Math.sin(o.rz || 0);
      // Rz * Rx * Ry (열 우선)
      g.uniformMatrix3fv(U.R, false, [e * a - f * s * b, f * a + e * s * b, -c * b, -f * c, e * c, s, e * b + f * s * a, f * b - e * s * a, c * a]);
      var pad = o.pad || 1.5; g.uniform2f(U.S, o.sx || 1, o.sy || 1); g.uniform2f(U.V, pad, pad * h / w); g.uniform1f(U.D, 4.6); g.uniform1f(U.tw, o.tw || 0); g.uniform1f(U.t, o.t || 0); g.uniform3fv(U.cA, k[0]); g.uniform3fv(U.cB, k[1]); g.uniform3fv(U.cC, k[2]); g.uniform3fv(U.cG, k[3]);
      var f = o.from || k; g.uniform3fv(U.eA, f[0]); g.uniform3fv(U.eB, f[1]); g.uniform3fv(U.eC, f[2]); g.uniform3fv(U.eG, f[3]); g.uniform1f(U.lv, o.lv === undefined ? 1 : o.lv);      // 새 색이 아래에서 차오른다
      [1, -1].forEach(function (z) { g.uniform1f(U.sd, z); g.drawElements(g.TRIANGLES, cnt, g.UNSIGNED_SHORT, 0); });
    } };
  };
})();
