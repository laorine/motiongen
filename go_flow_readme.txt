to run the Go with the flow AI :
after connecting to the machine,
go to /data_slow/Go-with-the-Flow
activate the virtual environment : conda activate goflow-local
run it (wait about 2 minutes): python cut_and_drag_gui.py


To add an image (or any file) to the machine from a personal computer :
scp -o ProxyJump=dubus-25@ssh.enst.fr ./image.png artishow_2026@137.194.176.64:~/
(don't foget to change dubus-25 and ./image.png)

to move a file from one direction to an other :
mv /home/artishow_2026/image.png /data_slow/Go-with-the-Flow/
(don't foget to change image.png or the directions)


Other usefull commands : 
btop : to see the activity of cpu, gpu, ram ...


Problems on installation (may help for later) : 
there was missing some modules : einops, GitPython and requests

