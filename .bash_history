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
apt-get update
apt-get install --reinstall nginx
cat /etc/nginx/nginx.conf
nginx
apt install php-fpm
apt update
apt install python3 python3-pip -y
pip3 install flask
apt install python3-venv -y
python3 -m venv myenv
source myenv/bin/activate
cd ~/downloads
pip install flask
nano app.py
python3 app.py
pwd
nano ~/templates/base.html
nano ~/templates/index.html
nano ~/templates/about.html
nano ~/templates/services.html
nano ~/app.py
python3 app.py
apt install sqlite3 -y
sqlite3 ~/database.db
python3 app.py
nano ~/templates/base.html
python3 app.py
nano ~/app.py
nano ~/templates/index.html
python3 app.py
sqlite3 ~/database.db
python3 app.py
sqlite3 ~/database.db
nano ~/app.py
nano ~/templates/index.html
nano ~/templates/base.html
nano ~/templates/blog.html
nano ~/templates/login.html
nano ~/templates/new_post.html
python3 app.py
nano ~/app.py
python3 app.py
nano ~/app.py
python3 app.py
nano ~/app.py
nano ~/templates/edit_post.html
nano ~/templates/blog.html
python3 app.py
sqlite3 ~/database.db
mkdir -p ~/static/uploads
nano ~/app.py
nano ~/templates/new_post.html
nano ~/templates/blog.html
nano ~/templates/new_post.html
nano ~/templates/edit_post.html
nano ~/app.py
python3 app.py
nano ~/templates/blog.html
python3 app.py
nano ~/app.py
nano ~/templates/index.html
nano ~/templates/404.html
nano ~/app.py
python3 app.py
nano ~/backup.sh
chmod +x ~/backup.sh
./backup.sh
cp ~/backups/*.db /sdcard/Download/.
nano ~/app.py
nano ~/templates/blog.html
python3 app.py
nano ~/templates/blog.html
python3 app.py
nano ~/templates/blog.html
python3 app.py
nano ~/templates/blog.html
python3 app.py
nano ~/templates/blog.html
python3 app.py
nano ~/app.py
pip install secure-smtplib
nano ~/templates/contact.html
nano ~/app.py
nano ~/templates/base.html
python3 app.py
nano ~/app.py
nano ~/templates/base.html
python3 app.py
nano ~/templates/contact.html
python3 app.py
nano ~/app.py
pwd
nano .gitignore
nano Procfile
pip install gunicorn
pip freeze > requirements.txt
apt install git -y
git init
git add .
git commit -m "Initial deployment ready"git init
git commit -m "Initial deployment ready"
git branch -M main
git remote set-url origin https://github.com/muokacommerce/Muoka_Commerce.git
git remote add origin https://github.com/muokacommerce/Muoka_Commerce.git instead
git push -u origin main
git remote add origin https://github.com/muokacommerce/Muoka_Commerce.git
git push -u origin main
git config --global --unset credential.helper
git push -u origin main
exit
source myenv/bin/activate
nano ~/templates/base.html
source ~/myenv/bin/activate
ls
nano ~/app.py
nano ~/templates/shop.html
nano ~/templates/add_product.html
nano ~/templates/base.html
git add .
git commit -m "Added Phase 1: Product Catalog"
git push origin main
git add .
git commit -m "Added Phase 1: Product Catalog"
git push origin main
import mongoose from 'mongoose';
const ProductSchema = new mongoose.Schema({
}, { timestamps: true });
export default mongoose.models.Product || mongoose.model('Product', ProductSchema);
import { NextResponse } from 'next/server';
import connectMongo from '@/lib/mongodb'; // Your DB connection function
import Product from '@/models/Product';
export async function POST(request) {
}mkdir -p models
nano models/Product.jsmkdir -p models
}mkdir -p models
nano models/Product.js
}mkdir -p models
mkdir -p models
nano models/Product.js
mkdir -p app/api/products
nano app/api/products/route.js
mkdir -p lib
nano lib/mongodb.js
npm install mongoose
pkg install mongoose
apt install mongoose
nano .env.local
rm -rf models
rm -rf lib
rm -rf app
nano ~/app.py
nano ~/templates/shop.html
nano ~/templates/blog.html
nano ~/templates/edit_post.html
git add .
git commit -m "Fixed image serving route"
git push origin main
nano ~/app.py
git add .
git commit -m "Fixed image upload permissions"
git push origin main
nano ~/app.py
nano ~/templates/blog.html
git add .
git commit -m "Fixed blog template"
git push origin main
git add .
git commit -m "Fixed blog template product variable"
git push origin main
nano ~/templates/blog.html
git status
git add .
git commit -m "Fixed blog template product variable"
git push origin main
nano ~/templates/blog.html
git add .
git commit -m "Fixed blog template product variable"
git push origin main
nano ~/app.py
nano ~/templates/cart.html
nano ~/templates/shop.html
nano ~/templates/base.html
git add
git add .
git commit -m "Updated clean base layout"
git push origin main
nano .gitignore
nano ~/app.py
nano ~/templates/cart.html
git add .
git commit -m "Fixed dictionary access in cart template"
git push origin main
