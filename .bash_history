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
source ~/myenv/bin/activate
nano ~/app.py
nano ~/templates/checkout.html
nano ~/templates/success.html
nano ~/templates/cart.html
git add .
git commit -m "Added Checkout and Orders database"
git push origin main
nano ~/app.py
nano ~/templates/admin_orders.html
nano ~/templates/base.html
git add .
git commit -m "Added Admin Order management"
git push origin main
nano ~/templates/admin_orders.html
git add .
git commit -m "Fixed admin orders template"
git push origin main
pip install stripe
pip freeze > requirements.txt
nano ~/.env.local
nano ~/app.py
nano ~/templates/cancel.html
nano ~/templates/admin_orders.html
git add .
git commit -m "Added order status badges to admin panel"
git push origin main
nano .gitignore
git rm -r --cached .cache
git add .
git commit -m "Removed pip cache from repository"
git push origin main
nano ~/app.py
git add .
git commit -m "Cleaned up checkout function indentation"
git push origin main
nano ~/app.py
git add .
git commit -m "Added DB migration for order status"
git push origin main
nano ~/app.py
git add .
git commit -m "Removed deprecated payment_method_types parameter"
git push origin main
nano ~/app.py
git add .
git commit -m "Fixed missing status field in admin orders"
git push origin main
nano ~/app.py
nano ~/templates/admin_orders.html
git add .
git commit -m "Fixed mark as shipped button"
git push origin main
nano ~/app.py
nano ~/templates/add_product.html
nano ~/templates/shop.html
nano ~/app.py
git add .
git commit -m "Fixed inventory deduction logic"
git push origin main
nano ~/app.py
nano ~/templates/checkout.htm
nano ~/templates/checkout.html
git add .
git commit -m "Fixed checkout summary HTML"
git push origin main
nano ~/app.py
git add .
git commit -m "Fixed indentation and added shipping to receipt"
git push origin main
nano ~/app.py
nano ~/templates/register.html
nano ~/templates/customer_login.html
nano ~/templates/my_orders.html
nano ~/templates/base.html
git add .
git commit -m "Added full customer accounts and order history"
git push origin main
nano ~/app.py
git add .
git commit -m "Fixed indentation error in checkout route"
git push origin main
nano ~/app.py
git add .
git commit -m "Fixed my_orders indentation"
git push origin main
nano ~/templates/base.html
git add .
git commit -m "Fixed navbar logic"
git push origin main
nano ~/app.py
git add .
git commit -m "Restored admin orders route"
git push origin main
nano ~/app.py
git add .
git commit -m "Added automated low stock alerts"
git push origin main
nano ~/app.py
git add .
git commit -m "Cleaned up checkout_success indentation"
git push origin main
nano ~/templates/base.html
git add .
git commit -m "Added SEO meta tags for Google and Social Media"
git push origin main
nano ~/app.py
nano ~/templates/checkout.html
nano ~/app.py
git add .
git commit -m "Added custom shipping zones"
git push origin main
nano ~/app.py
git add .
git commit -m "Fixed indentation for email body"
git push origin main
nano ~/templates/checkout.html
sqlite3 ~/database.db "ALTER TABLE orders ADD COLUMN shipping_zone TEXT;"
sqlite3 ~/database.db ".tables"
git status
git add .
git commit -m "Added onchange trigger to shipping dropdown"
git push origin main
nano ~/templates/checkout.html
git add .
git commit -m "Fixed JS for dynamic shipping display"
git push origin main
nano ~/app.py
git add .
git commit -m "Cleaned up checkout try/except block"
git push origin main
git add .
git commit -m "Cleaned up checkout try/except block"
git push origin main
nano ~/app.py
git add .
git commit -m "Fixed checkout syntax and indentation"


nano ~/app.py
git add .
git commit -m "Complete clean rewrite of
git push origin main
nano ~/app.py
git add .
git commit -m "Fixed login route indentation and os import"
git push origin main
nano ~/templates/base.html
git add .
git commit -m "Added logo to navbar and fixed indentation"
git push origin main
