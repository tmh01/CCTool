## **CCTool**

Based on the proposed approach, we develop a tool called CCTool. CCTool consists of two modules, i.e., a *modeler* and a *generator*. The modeler is realized using the open-source Petri net tool PIPE (Platform Independent Petri net Editor), which can be used to visually model choreographies and CBPs. By taking as input a choreography and a CBP defined in the modeler, CCTool can construct a delegate for each business process in the CBP, which can be achieved by running the python file “run_cds.py”.

Fig. 1 shows the screenshot of CCTool, where the choreography and CBP of our motivating example are modeled, respectively. Fig. 2 shows the delegates for CL and SU built by CCTool.

<img src="README_assets/media/image1.png" style="width:5.76806in;height:4.15764in" />

<img src="README_assets/media/image2.png" style="width:5.76806in;height:4.15764in" />

Fig. 1. Motivating example modeled by CCTool

<img src="README_assets/media/image3.png" style="width:5.76806in;height:1.15139in" />

<img src="README_assets/media/image4.png" style="width:5.76806in;height:1.09931in" />

Fig. 2. Delegates built by CCTool
