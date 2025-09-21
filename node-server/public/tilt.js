const socket = io();

const tiltBtn = document.getElementById("tiltBtn");

function setupDeviceOrientationListener() {
  window.addEventListener("deviceorientation", (event) => {
    const alpha = event.alpha || 0; // z-axis rotation
    const beta = event.beta || 0;   // x-axis tilt
    const gamma = event.gamma || 0; // y-axis tilt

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
        } else {
          console.warn("orientation permission denied");
        }
      })
      .catch(console.error);
  });
} else {
  setupDeviceOrientationListener();
}
