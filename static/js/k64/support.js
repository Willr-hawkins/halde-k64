/*
  Keeping the 3D from ever breaking the page. Imports nothing from Three.js,
  so it still works if Three.js itself fails to load.
*/

// Renderer names browsers report when WebGL is drawn on the CPU instead of a GPU
const SOFTWARE_RENDERER = /swiftshader|llvmpipe|softpipe|software|basic render driver/i;

// Three.js needs WebGL 2. By default this also says no when the browser would
// draw on the CPU (no GPU, or a blocklisted driver): the spinning grinder would
// stutter and slow the whole page there, so those visitors keep the SVG poster.
// The dev lab passes allowSoftware so it can still be checked without a GPU.
export function hasWebGL({ allowSoftware = false } = {}) {
    try {
      if (!window.WebGL2RenderingContext) return false;
      const canvas = document.createElement("canvas");
      const gl = canvas.getContext("webgl2", { failIfMajorPerformanceCaveat: !allowSoftware });
      if (!gl) return false;

      let software = false;
      const info = gl.getExtension("WEBGL_debug_renderer_info");
      if (info) software = SOFTWARE_RENDERER.test(gl.getParameter(info.UNMASKED_RENDERER_WEBGL));

      gl.getExtension("WEBGL_lose_context")?.loseContext(); // hand the test context straight back
      return allowSoftware || !software;
    } catch {
      return false;
    }
  }

  // Stop rendering while the canvas is scrolled off-screen or the tab is hidden
  export function pauseWhenHidden(stage, element) {
    let onScreen = true;
  
    const update = () => {
      if (onScreen && !document.hidden) {
        stage.start();
      } else {
        stage.stop();
      }
    };
  
    const observer = new IntersectionObserver(([entry]) => {
      onScreen = entry.isIntersecting;
      update();
    });
    observer.observe(element);
    document.addEventListener("visibilitychange", update);
  
    return () => {
      observer.disconnect();
      document.removeEventListener("visibilitychange", update);
    };
  }
  
  // Free the graphics memory used by everything inside `root`
  export function disposeObject(root) {
    root.traverse((object) => {
      object.geometry?.dispose();
  
      const materials = [object.material].flat().filter(Boolean);
      for (const material of materials) {
        for (const value of Object.values(material)) {
          if (value?.isTexture) value.dispose();
        }
        material.dispose();
      }
    });
  }