// The pool inside the founders' screen is live: every cursor that touches it
// leaves rings. The painting is bent by a sum of fading ripples, which is far
// cheaper than a simulation and needs no memory between frames.
const DROPS = 10;
const vertex = 'attribute vec2 p;varying vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0,1);}';
const fragment = `precision highp float;varying vec2 v;uniform sampler2D art;uniform float t;uniform vec4 d[${DROPS}];uniform float ratio;
void main(){
  vec2 uv=vec2(v.x,1.-v.y),n=vec2(0.);
  vec3 still=texture2D(art,uv).rgb;
  // Only the water moves: the rim, the deck and the ball are warm, the water is not.
  float wet=smoothstep(-.02,.1,still.g-still.r)*smoothstep(.0,.06,min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)));
  n+=.0016*vec2(sin(uv.y*31.+t*1.1)+sin(uv.x*17.-t*.8),cos(uv.x*27.+t*.9)+sin(uv.y*13.+t));
  for(int i=0;i<${DROPS};i++){
    vec2 q=(uv-d[i].xy)*vec2(ratio,1.6);float age=t-d[i].z,r=length(q)+1e-4,front=age*.42;
    float ring=sin((r-front)*62.)*exp(-pow((r-front)*9.,2.))*exp(-age*1.05)*d[i].w*step(0.,age);
    n+=q/r*ring*.02;
  }
  // A ripple must not pull the ball or the rim into the water.
  vec3 bent=texture2D(art,uv+n*wet).rgb;
  vec3 c=mix(still,bent,wet*smoothstep(-.02,.1,bent.g-bent.r));
  c+=wet*clamp((n.x*.7-n.y)*7.,-.09,.2);
  gl_FragColor=vec4(c,1.);
}`;

export function water(canvas, art) {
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
  const corner = gl.getAttribLocation(program, 'p');
  gl.enableVertexAttribArray(corner);
  gl.vertexAttribPointer(corner, 2, gl.FLOAT, false, 0, 0);
  gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, art);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  const at = name => gl.getUniformLocation(program, name);
  const time = at('t'), drops = at('d');
  const data = new Float32Array(DROPS*4).fill(-99);
  gl.uniform1f(at('ratio'), art.naturalWidth/art.naturalHeight);
  let next = 0;
  return {
    drop(x, y, strength, now) {
      data.set([x, y, now/1000, strength], next*4);
      next = (next+1)%DROPS;
    },
    draw(now) {
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform1f(time, now/1000); gl.uniform4fv(drops, data);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    },
    // iPhones allow only a little graphics memory, so give it back at once.
    release() { gl.getExtension('WEBGL_lose_context')?.loseContext(); },
  };
}
