/*
  Keeping the 3D from ever breaking the page. Imports nothing from Three.js,
  so it still works if Three.js itself fails to load.
*/

// Three.js needs WebGL 2
export function hasWebGL() {
    try {
      const canvas = document.createElement("canvas");
      return Boolean(window.WebGL2RenderingContext && canvas.getContext("webgl2"));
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