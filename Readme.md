# Android Call Graph Explorer

This project builds an interactive call graph explorer for Android AOSP source code.

Pipeline:

AOSP Source
↓
Doxygen XML
↓
Python XML Parser
↓
Call Graph Generation
↓
FlatBuffers Binary
↓
Backend API
↓
Web UI Visualization


---

# 1. Clone Repository

git clone https://github.com/<your-user>/android-callgraph.git
cd android-callgraph


---

# 2. Install Dependencies

sudo apt update

sudo apt install git
sudo apt install doxygen
sudo apt install graphviz
sudo apt install python3-pip

pip install flask flask-cors flatbuffers


---

# 3. Download Android 13 Source

mkdir -p analysis/source/android13
cd analysis/source/android13

git clone https://android.googlesource.com/platform/frameworks/base frameworks_base
git clone https://android.googlesource.com/platform/system/core system_core
git clone https://android.googlesource.com/platform/art art_runtime


---

# 4. Checkout Android 13 Tag

cd frameworks_base
git checkout android-13.0.0_r3
cd ..

cd system_core
git checkout android-13.0.0_r3
cd ..

cd art_runtime
git checkout android-13.0.0_r3
cd ..

cd ../../..


Run Doxygen:

doxygen Doxyfile


Output will appear in:

xml/


---

# 6. Parse XML and Build Graph

cd parser

python3 parse_xml.py


This extracts:

functions
caller relationships
callee relationships


---

# 7. Build Graph Matrix

python3 build_matrix_graph.py


This creates:

parser/callgraph_matrix.bin


---

# 8. Convert Graph to FlatBuffers

Generate Python bindings:

flatc --python flatbuffers_schema/callgraph.fbs


Build FlatBuffer:

python3 build_flatbuffer.py


Final graph file:

parser/callgraph_matrix.bin


---

# 9. Start Backend

cd ../backend

python3 server.py


Server runs at:

http://localhost:5000


Example APIs:

/dirs/13
/files/13/frameworks_base
/functions/13/frameworks_base/file.cpp
/reach/functionName/3


---

# 10. Start Frontend

cd ../ui

python3 -m http.server 8080


Open browser:

http://localhost:8080


