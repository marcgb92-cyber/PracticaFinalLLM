// Robot 3D (Three.js) de la cabecera.

(function () {
  let escena = null;
  let estado = "hola";
  let desde = performance.now();
  let ultimoTexto = "";
  let ultimoCambio = 0;

  function crearRobot(hueco) {
    const T = THREE;
    const renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    renderer.outputEncoding = T.sRGBEncoding;
    renderer.shadowMap.enabled = true;
    renderer.setSize(hueco.clientWidth, hueco.clientHeight);
    hueco.appendChild(renderer.domElement);
    hueco.classList.add("on");

    const scene = new T.Scene();
    const camera = new T.PerspectiveCamera(30, hueco.clientWidth / hueco.clientHeight, 0.1, 100);
    camera.position.set(0, 2.6, 13);
    camera.lookAt(0, 2.25, 0);

    scene.add(new T.HemisphereLight(0xeaf4ff, 0x4a5a78, 0.95));
    const luz = new T.DirectionalLight(0xffffff, 1.15);
    luz.position.set(3.5, 7, 6);
    luz.castShadow = true;
    scene.add(luz);

    const mat = (color, extra) =>
      new T.MeshStandardMaterial(Object.assign({ color: color, roughness: 0.45 }, extra || {}));
    const blanco = mat(0xeef4fb, { roughness: 0.3 });
    const azul = mat(0x0b2a4f);
    const amarillo = mat(0xf6c445, { roughness: 0.6, emissive: 0x3a2600 });
    const rojo = mat(0xe85d2a);
    const pantalla = mat(0x081a33, { roughness: 0.15, metalness: 0.35 });
    const luzOjos = new T.MeshStandardMaterial({ color: 0x57d6ff, emissive: 0x57d6ff, emissiveIntensity: 1.3 });
    const luzAntena = new T.MeshStandardMaterial({ color: 0x8aa4c4, emissive: 0x8aa4c4, emissiveIntensity: 0.4 });

    function pieza(geo, material, padre, pos, escala, rot) {
      const m = new T.Mesh(geo, material);
      m.position.set(pos[0], pos[1], pos[2]);
      if (escala) m.scale.set(escala[0], escala[1], escala[2]);
      if (rot) m.rotation.set(rot[0], rot[1], rot[2]);
      m.castShadow = true;
      padre.add(m);
      return m;
    }
    const esfera = (r) => new T.SphereGeometry(r, 32, 16);

    const robot = new T.Group();
    scene.add(robot);

    const suelo = new T.Mesh(new T.CircleGeometry(2.4, 48), new T.ShadowMaterial({ opacity: 0.25 }));
    suelo.rotation.x = -Math.PI / 2;
    suelo.position.y = -0.28;
    suelo.receiveShadow = true;
    scene.add(suelo);

    pieza(esfera(0.42), azul, robot, [-0.5, -0.05, 0.1], [1, 0.55, 1.3]);
    pieza(esfera(0.42), azul, robot, [0.5, -0.05, 0.1], [1, 0.55, 1.3]);
    pieza(new T.CapsuleGeometry(0.85, 0.55, 12, 32), blanco, robot, [0, 1.15, 0], [1, 1, 0.82]);

    const panel = new T.Group();
    panel.position.set(0, 1.2, 0.68);
    robot.add(panel);
    pieza(new T.BoxGeometry(0.95, 0.72, 0.08), mat(0x7cc4f2), panel, [0, 0, 0]);
    pieza(new T.ConeGeometry(0.34, 0.4, 32), mat(0x5b3a29, { roughness: 0.9 }), panel, [0, -0.04, 0.06]);
    pieza(new T.ConeGeometry(0.14, 0.16, 32), blanco, panel, [0, 0.09, 0.07]);
    pieza(new T.BoxGeometry(0.95, 0.17, 0.1), mat(0x0b4f8a), panel, [0, -0.28, 0.03]);

    pieza(new T.CylinderGeometry(0.22, 0.27, 0.32, 24), azul, robot, [0, 2.06, 0]);
    const cabeza = new T.Group();
    cabeza.position.set(0, 2.2, 0);
    robot.add(cabeza);
    pieza(new T.SphereGeometry(1, 48, 32), blanco, cabeza, [0, 0.75, 0], [1.25, 0.95, 1]);
    pieza(new T.SphereGeometry(1, 48, 32), pantalla, cabeza, [0, 0.72, 0.55], [0.95, 0.62, 0.5]);
    const ojos = new T.Group();
    cabeza.add(ojos);
    pieza(esfera(0.13), luzOjos, ojos, [-0.33, 0.84, 1.02], [1, 1.25, 0.5]);
    pieza(esfera(0.13), luzOjos, ojos, [0.33, 0.84, 1.02], [1, 1.25, 0.5]);
    const boca = pieza(new T.CapsuleGeometry(0.05, 0.24, 8, 16), luzOjos, cabeza, [0, 0.5, 1.0], null, [0, 0, Math.PI / 2]);
    pieza(new T.CylinderGeometry(0.2, 0.2, 0.2, 24), amarillo, cabeza, [-1.24, 0.75, 0], null, [0, 0, Math.PI / 2]);
    pieza(new T.CylinderGeometry(0.2, 0.2, 0.2, 24), amarillo, cabeza, [1.24, 0.75, 0], null, [0, 0, Math.PI / 2]);

    const sombrero = new T.Group();
    sombrero.position.set(0, 1.5, 0);
    sombrero.rotation.z = 0.08;
    cabeza.add(sombrero);
    pieza(new T.CylinderGeometry(1.55, 1.6, 0.07, 64), amarillo, sombrero, [0, 0, 0]);
    pieza(new T.CylinderGeometry(0.72, 0.83, 0.52, 48), amarillo, sombrero, [0, 0.28, 0]);
    pieza(new T.CylinderGeometry(0.845, 0.85, 0.13, 48), rojo, sombrero, [0, 0.1, 0]);
    pieza(new T.CylinderGeometry(0.04, 0.04, 0.45, 12), azul, sombrero, [0, 0.75, 0]);
    pieza(esfera(0.11), luzAntena, sombrero, [0, 1.0, 0]);

    function brazo(x, giro) {
      const hombro = new T.Group();
      hombro.position.set(x, 1.6, 0);
      hombro.rotation.z = giro;
      robot.add(hombro);
      pieza(new T.CapsuleGeometry(0.17, 0.6, 8, 16), blanco, hombro, [0, -0.45, 0]);
      pieza(esfera(0.22), amarillo, hombro, [0, -0.95, 0]);
      return hombro;
    }
    const brazoIzq = brazo(-0.98, -0.22);
    const brazoDer = brazo(0.98, 0.22);

    const puntos = new T.Group();
    puntos.position.set(1.4, 3.9, 0.4);
    pieza(esfera(0.09), blanco, puntos, [0, 0, 0]);
    pieza(esfera(0.12), blanco, puntos, [0.3, 0.28, 0]);
    pieza(esfera(0.16), blanco, puntos, [0.65, 0.6, 0]);
    puntos.scale.setScalar(0.001);
    robot.add(puntos);

    return { renderer, scene, camera, robot, cabeza, ojos, boca, luzAntena, brazoIzq, brazoDer, puntos };
  }

  function mirarChat() {
    let nuevo = "quieto";
    if (document.querySelector(".message.bot.pending")) {
      nuevo = "piensa";
    } else {
      const respuestas = document.querySelectorAll('[data-testid="bot"]');
      const texto = respuestas.length ? respuestas[respuestas.length - 1].innerText : "";
      if (texto !== ultimoTexto) {
        ultimoTexto = texto;
        ultimoCambio = performance.now();
      }
      if (performance.now() - ultimoCambio < 500 && texto) nuevo = "habla";
    }
    if (estado === "hola" && performance.now() - desde < 2500) nuevo = "hola";
    if (nuevo !== estado) {
      estado = nuevo;
      desde = performance.now();
    }
  }

  const suave = (a, b, k) => a + (b - a) * k;

  function animar(ahora) {
    const R = escena;
    const t = ahora / 1000;

    R.robot.position.y = Math.sin(t * 2) * 0.06;
    R.cabeza.rotation.x = suave(R.cabeza.rotation.x, estado === "piensa" ? -0.22 : 0, 0.08);
    R.cabeza.rotation.z = suave(R.cabeza.rotation.z,
      estado === "piensa" ? 0.16 : estado === "habla" ? Math.sin(t * 3) * 0.06 : 0, 0.08);

    R.ojos.scale.y = t % 4.2 < 0.12 ? 0.12 : 1;

    const abierta = estado === "habla" ? 1 + 2.6 * Math.abs(Math.sin(t * 13)) : 1;
    R.boca.scale.x = suave(R.boca.scale.x, abierta, 0.5);

    const color = estado === "piensa" ? 0xf6c445 : estado === "habla" ? 0x57d6ff : 0x8aa4c4;
    R.luzAntena.color.setHex(color);
    R.luzAntena.emissive.setHex(color);
    R.luzAntena.emissiveIntensity = estado === "piensa" ? 0.6 + 0.6 * Math.abs(Math.sin(t * 6)) : 0.8;

    const segundos = (ahora - desde) / 1000;
    const izq = estado === "hola" ? -2.4 + Math.sin(segundos * 9) * 0.35
      : estado === "habla" ? -0.3 + Math.sin(t * 5) * 0.15 : -0.22;
    R.brazoIzq.rotation.z = suave(R.brazoIzq.rotation.z, izq, 0.2);
    R.brazoDer.rotation.z = suave(R.brazoDer.rotation.z, estado === "habla" ? 0.3 - Math.sin(t * 5) * 0.15 : 0.22, 0.2);

    R.puntos.scale.setScalar(suave(R.puntos.scale.x, estado === "piensa" ? 1 : 0.001, 0.15));
    R.puntos.position.y = 3.9 + Math.sin(t * 3) * 0.06;

    R.renderer.render(R.scene, R.camera);
    requestAnimationFrame(animar);
  }

  const espera = setInterval(function () {
    const hueco = document.getElementById("robot3d");
    if (!hueco || !window.THREE) return;
    clearInterval(espera);
    try {
      escena = crearRobot(hueco);
    } catch (e) {
      console.warn("No se puede mostrar el robot 3D:", e);
      return;
    }
    setInterval(mirarChat, 150);
    requestAnimationFrame(animar);
  }, 200);

})();
