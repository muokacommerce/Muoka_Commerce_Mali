mkdir ~/mysite
cd ~/mysite
echo "<h1>Hello from Termux Ubuntu!</h1>" > index.html
python3 -m http.server 8080
cd ~
apt update
apt install nginx
nginx
nginx -s stop
nano /etc/nginx/sites-available/default
nginx
nano /var/www/html/index.html
pkg install net-tools
apt install net-tools
ifconfig
exit
nano /etc/nginx/sites-available/default
nginx -t
nginx -s reload
source myenv/bin/activate
python3 app.py
mkdir ~/templates
nano ~/templates/index.html
nano ~/app.py
python3 app.py
exit
