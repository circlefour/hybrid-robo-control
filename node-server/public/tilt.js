const socket = io();
const tiltBtn = document.getElementById("tiltBtn");
const img = document.getElementById('gunon');
const c   = document.getElementById('canvas');
const ctx = c.getContext('2d');
const aVal = document.getElementById('alpha');
const bVal = document.getElementById('beta');
const gVal = document.getElementById('gamma');

let prev = {beta:null, gamma:null, t:null};

function rotateBackground(alpha, beta, gamma) {
	let dispBeta  = Math.max(-90, Math.min(90, beta));
    let dispGamma = Math.max(-45, Math.min(45, gamma));

    // convert to percentage (center = 50%)
    let x = 50 + (dispGamma / 45) * 50; // left/right
    let y = 50 + (dispBeta  / 90) * 50; // up/down

    document.body.style.backgroundPosition = `${x}% ${y}%`;
}

function setupArrow(alpha, beta, gamma) {
	const now = performance.now();
	if (prev.t !== null) {
		const dt = (now - prev.t) / 1000;
		let dBeta = (beta - prev.beta) / dt;
		let dGamma = (gamma - prev.gamma) / dt;

		// wrap protection for gamma around ±180
		if (dGamma > 180) dGamma -= 360;
		if (dGamma < -180) dGamma += 360;

		drawArrow(dGamma, -dBeta);
	}
	prev = {beta:beta, gamma:gamma, t:now};
}

function setupDeviceOrientationListener() {
  window.addEventListener("deviceorientation", (event) => {
    const alpha = event.alpha || 0; // z-axis rotation
    const beta = event.beta || 0;   // x-axis tilt
    const gamma = event.gamma || 0; // y-axis tilt

	img.style.transform = `rotateX(${beta}deg) rotateY(${gamma}deg) rotateZ(${-alpha}deg)`;

	aVal.textContent = alpha.toFixed(2);
	bVal.textContent = beta.toFixed(2);
	gVal.textContent = gamma.toFixed(2);
	
    socket.emit("tilt", { a: alpha, b: beta, g: gamma });
  });
}

// Tilt permission (iOS 13+)
if (
  typeof DeviceOrientationEvent !== "undefined" &&
  typeof DeviceOrientationEvent.requestPermission === "function"
) {
  tiltBtn.addEventListener("click", () => {
    DeviceOrientationEvent.requestPermission()
      .then((response) => {
        if (response === "granted") {
          setupDeviceOrientationListener();
          tiltBtn.remove();
		  img.style.display = 'block';
        } else {
          console.warn("orientation permission denied");
        }
      })
      .catch(console.error);
  });
} else {
  setupDeviceOrientationListener();
  tiltBtn.remove();
  img.style.display = 'block';
}

function drawArrow(vx, vy) {
	ctx.clearRect(0,0,c.width,c.height);
    ctx.save();
    ctx.translate(c.width/2, c.height/2);

    // scale so big motion shows a bigger arrow
    const scale = 1.5; // tweak sensitivity
    ctx.beginPath();
    ctx.moveTo(0,0);
    ctx.lineTo(vx*scale, vy*scale);
    ctx.strokeStyle = "#0f0";
    ctx.lineWidth = 4;
    ctx.stroke();

    // draw a small arrowhead
    const angle = Math.atan2(vy,vx);
    const len = Math.hypot(vx,vy)*scale;
    ctx.beginPath();
    ctx.moveTo(vx*scale, vy*scale);
    ctx.lineTo(vx*scale - 10*Math.cos(angle - Math.PI/6),
               vy*scale - 10*Math.sin(angle - Math.PI/6));
    ctx.lineTo(vx*scale - 10*Math.cos(angle + Math.PI/6),
               vy*scale - 10*Math.sin(angle + Math.PI/6));
    ctx.closePath();
    ctx.fillStyle = "#0f0";
    ctx.fill();

    ctx.restore();
}
