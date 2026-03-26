const API = "http://localhost:5000";
let currentFunction = null
/* ---------------- DIRECTORIES ---------------- */

async function loadDirectories() {
  try {
    const version = document.getElementById("version").value;

    const url = `${API}/dirs/${encodeURIComponent(version)}`;
    console.log("Request:", url);

    const res = await fetch(url);

    if (!res.ok) {
      throw new Error(`API error: ${res.status}`);
    }

    const dirs = await res.json();

    const list = document.getElementById("directories");
    list.innerHTML = "";

    dirs.forEach((d) => {
      const li = document.createElement("li");
      li.textContent = d;
      li.onclick = () => loadFiles(version, d);
      list.appendChild(li);
    });
  } catch (e) {
    console.error("Directory load error:", e);
    document.getElementById("directories").innerHTML =
      "<li>Failed to load directories</li>";
  }
}

/* ---------------- FILES ---------------- */

async function loadFiles(version, dir){

const res = await fetch(`${API}/files/${version}/${dir}`)
const data = await res.json()

const fileList = document.getElementById("files")
fileList.innerHTML = ""

const funcList = document.getElementById("functions")
funcList.innerHTML = ""

/* show subdirectories */

data.dirs.forEach(d => {

const li = document.createElement("li")
li.textContent = d

li.onclick = () => loadFiles(version, dir + "/" + d)

fileList.appendChild(li)

})

/* show files */

data.files.forEach(f => {

const li = document.createElement("li")
li.textContent = "📄 " + f

li.onclick = () => loadFunctions(version, dir, f)

fileList.appendChild(li)

})

}

/* ---------------- FUNCTIONS ---------------- */

async function loadFunctions(version, dir, file) {
  try {
    const url = `${API}/functions/${encodeURIComponent(version)}/${encodeURIComponent(dir)}/${encodeURIComponent(file)}`;
    // console.log("Request:", url);

    const res = await fetch(url);
    const funcs = await res.json();

    const list = document.getElementById("functions");
    list.innerHTML = "";

    funcs.forEach((fn) => {
      const li = document.createElement("li");
      li.textContent = fn;

      li.onclick = () => {
        loadGraph(fn);
        loadSource(`${dir}/${file}`);
      };

      list.appendChild(li);
    });
  } catch (e) {
    console.error("Functions load error:", e);
  }
}

/* ---------------- SOURCE CODE ---------------- */

async function loadSource(file) {
  try {
    const url = `${API}/source/${encodeURIComponent(file)}`;
    console.log("Request:", url);

    const res = await fetch(url);
    const data = await res.json();

    document.getElementById("codeViewer").textContent = data.code;
  } catch (e) {
    console.error("Source load error:", e);
  }
}

/* ---------------- GRAPH ---------------- */

async function loadGraph(functionName){

currentFunction = functionName

const depth=document.getElementById("depth").value

const res=await fetch(`${API}/reach/${functionName}/${depth}`)
const edges=await res.json()

drawGraph(functionName,edges)

}

/* ---------------- GRAPH DRAW ---------------- */

function drawGraph(center, edges) {
  const nodes = {};
  const links = [];

  edges.forEach((e) => {
    nodes[e[0]] = { id: e[0] };
    nodes[e[1]] = { id: e[1] };

    links.push({ source: e[0], target: e[1] });
  });

  const nodeList = Object.values(nodes);

  const graphWindow = window.open("", "_blank", "width=1000,height=800")

graphWindow.document.write(`
<html>
<head>
<title>Call Graph</title>
<script src="https://d3js.org/d3.v7.min.js"></script>
</head>
<body>
<svg width="900" height="700"></svg>
</body>
</html>
`)

const svg = d3.select(graphWindow.document).select("svg")

  const sim = d3.forceSimulation(nodeList)
.force("link", d3.forceLink(links).distance(140).id(d=>d.id))
.force("charge", d3.forceManyBody().strength(-1200))
.force("collision", d3.forceCollide().radius(60))
.force("center", d3.forceCenter(450,350))
  svg.append("defs")
.append("marker")
.attr("id","arrow")
.attr("viewBox","0 -5 10 10")
.attr("refX",25)
.attr("refY",0)
.attr("markerWidth",6)
.attr("markerHeight",6)
.attr("orient","auto")
.append("path")
.attr("d","M0,-5L10,0L0,5")
.attr("fill","#999")
 const link=svg.selectAll("line")
.data(links)
.enter()
.append("line")
.attr("stroke","#999")
.attr("marker-end","url(#arrow)")

  const node = svg
    .selectAll("circle")
    .data(nodeList)
    .enter()
    .append("circle")
    .attr("r", 10)
    .attr("fill", (d) => (d.id === center ? "red" : "steelblue"))
    .on("click", (e, d) => loadGraph(d.id));

  const label = svg
    .selectAll("text")
    .data(nodeList)
    .enter()
    .append("text")
    .text((d) => d.id)
    .attr("font-size", 10);

  sim.on("tick", () => {
    link
      .attr("x1", (d) => d.source.x)
      .attr("y1", (d) => d.source.y)
      .attr("x2", (d) => d.target.x)
      .attr("y2", (d) => d.target.y);

    node.attr("cx", (d) => d.x).attr("cy", (d) => d.y);

    label.attr("x", (d) => d.x + 12).attr("y", (d) => d.y);
  });
}

/* ---------------- INIT ---------------- */

window.onload = () => {
  loadDirectories();
};

document.getElementById("depth").addEventListener("change", () => {

if(currentFunction){

loadGraph(currentFunction)

}

});