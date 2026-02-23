document.getElementById("uploadForm").addEventListener("submit", async function(e){
  e.preventDefault();
  const formData = new FormData(this);

  document.getElementById("loading").style.display = "block";
  document.getElementById("result").style.display = "none";

  try {
    const response = await fetch("http://127.0.0.1:5000/upload", {
      method: "POST",
      body: formData
    });
    const result = await response.json();
    if(result.status === "success") {
      document.getElementById("result").style.display = "block";
      document.getElementById("videoSource").src = result.dubbed_video;
      document.getElementById("dubbedVideo").load();
      document.getElementById("downloadLink").href = result.dubbed_video;
    } else {
      alert("Error: " + result.message);
    }
  } catch(err){
    alert("Server not responding");
  }
  
  document.getElementById("loading").style.display = "none";
});
