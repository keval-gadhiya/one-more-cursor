// The pool on the screen: a tiled floor seen through moving water, with a ball
// floating in it. A nod to Evan Wallace's WebGL Water, drawn anew. Rings are a
// sum of fading ripples, far cheaper than a simulation.
const DROPS = 8;
const vertex = 'attribute vec2 p;varying vec2 v;void main(){v=vec2(p.x*.5+.5,.5-p.y*.5);gl_Position=vec4(p,0,1);}';
const fragment = `precision highp float;varying vec2 v;uniform float t,ratio;uniform vec4 d[${DROPS}];
float rise(vec2 q){
  float h=.010*(sin(q.x*7.+t*.9+sin(q.y*5.+t*.6))+sin(q.y*9.-t*.7+sin(q.x*4.-t*.5)));
  for(int i=0;i<${DROPS};i++){
    vec2 e=q-vec2(d[i].x*ratio,d[i].y);float age=t-d[i].z,r=length(e),front=age*.3;
    h+=step(0.,age)*sin((r-front)*52.)*exp(-pow((r-front)*8.5,2.))*exp(-age*1.0)*d[i].w*.032;
  }
  return h;
}
float web(vec2 q){
  float a=0.;
  for(int i=0;i<3;i++){float k=float(i);q+=.32*vec2(sin(q.y*2.1+t*.55+k*1.9),cos(q.x*1.9-t*.47+k));a+=pow(1.-abs(sin(q.x*1.7+cos(q.y*1.5+k))),7.);}
  return a*.33;
}
void main(){
  vec2 q=vec2(v.x*ratio,v.y);float e=.004,h=rise(q);
  vec2 n=vec2(rise(q+vec2(e,0.))-h,rise(q+vec2(0.,e))-h)/e;
  vec2 f=q+n*.055;
  vec2 g=abs(fract(f*11.)-.5);float grout=smoothstep(.43,.485,max(g.x,g.y));
  vec2 id=floor(f*11.);float vary=fract(sin(dot(id,vec2(12.9,78.2)))*437.5);
  vec3 deep=vec3(.27,.49,.52),shoal=vec3(.52,.75,.70);
  vec3 c=mix(deep,shoal,.42+.34*(1.-v.y)+.12*vary);
  c=mix(c,vec3(.72,.86,.79),grout*.42);
  c+=vec3(.95,.92,.72)*web(f*6.)*.34;
  // the ball, its shadow on the floor, its bobbing
  vec2 b=vec2(ratio*.66,.46+.012*sin(t*.9));float R=.13,s=length(f-b-vec2(.05,.085));
  c*=1.-.42*smoothstep(R*1.15,R*.7,s);
  float r=length(q-b);
  float wet=smoothstep(R,R+.05,r);
  c+=wet*clamp(dot(n,vec2(-.55,-.83))*.42,-.16,.5);
  if(r<R+.004){
    vec2 m=(q-b)/R;float z=sqrt(max(0.,1.-dot(m,m)));float l=clamp(dot(vec3(m,z),normalize(vec3(-.45,-.65,.62))),0.,1.);
    vec3 k=mix(vec3(.55,.2,.24),vec3(.94,.50,.34),smoothstep(.1,.75,l));k=mix(k,vec3(1.,.82,.6),smoothstep(.86,.98,l)*.8);
    c=mix(c,k,smoothstep(R+.003,R-.003,r));
  }
  gl_FragColor=vec4(c,1.);
}`;

export function water(canvas) {
  const gl = canvas.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' });
  if (!gl) return null;
  const program = gl.createProgram();
  for (const [type, source] of [[gl.VERTEX_SHADER, vertex], [gl.FRAGMENT_SHADER, fragment]]) {
    const shader = gl.createShader(type);
    gl.shaderSource(shader, source); gl.compileShader(shader); gl.attachShader(program, shader);
  }
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return null;
  gl.useProgram(program);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1,-1,3,-1,-1,3]), gl.STATIC_DRAW);
  const corner = gl.getAttribLocation(program, 'p'), at = name => gl.getUniformLocation(program, name);
  gl.enableVertexAttribArray(corner);
  gl.vertexAttribPointer(corner, 2, gl.FLOAT, false, 0, 0);
  const time = at('t'), ratio = at('ratio'), drops = at('d'), data = new Float32Array(DROPS*4), born = performance.now()-6000;
  for (let i = 0; i < DROPS; i++) data[i*4+2] = 1e6;
  let next = 0;
  const seconds = now => Math.max(0, now-born)/1000;
  return {
    drop(x, y, strength, now) { data.set([x, y, seconds(now), strength], next*4); next = (next+1)%DROPS; },
    draw(now) {
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform1f(time, seconds(now)); gl.uniform1f(ratio, canvas.width/canvas.height); gl.uniform4fv(drops, data);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
    // iPhones allow only a little graphics memory, so give it back at once.
    release() { gl.getExtension('WEBGL_lose_context')?.loseContext(); },
  };
}
