# CloudExpense - He Thong Quan Ly Chi Tieu Ca Nhan (Bai Ca Nhan 2)

- Sinh vien thuc hien: Pham Tran Van Son - MSSV: 2324802010117
- Lop hoc phan: D23CNTT02- VCNS.CQ.T102 (Dien toan dam may)
- May chu ao (VPS): vps-2324802010117 (192.168.100.10)

## 1. Kien truc he thong 3 tang tren VPS
- Reverse Proxy: Nginx lang nghe cong 80/tcp, chuyen tiep vao [http://127.0.0.1:8000](http://127.0.0.1:8000)
- Backend: Python Flask + Gunicorn chay dich vu systemd (chi lang nghe noi bo 127.0.0.1:8000)
- Frontend: HTML5 / CSS3 / Fetch REST API (Dang ky, Dang nhap bam mat khau scrypt, CRUD khoan chi)
- Co so du lieu: MariaDB chi lang nghe noi bo 127.0.0.1:3306, tai khoan rieng appuser_117
- Tuong lua UFW: Mac dinh chan chieu vao (deny incoming), chi mo 22/tcp (192.168.100.0/24) va 80/tcp

## 2. Huong dan cai dat lai tu dau tren Ubuntu Server LTS

Buoc 1 - Cai dat cac goi phan mem he thong:
    sudo apt update && sudo apt install -y python3-venv python3-pip mariadb-server nginx ufw git
    sudo systemctl enable --now mariadb nginx

Buoc 2 - Khoi tao CSDL MariaDB va nguoi dung rieng:
    sudo mariadb -e "CREATE DATABASE qlchitieu_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;"
    sudo mariadb -e "CREATE USER 'appuser_117'@'localhost' IDENTIFIED BY 'MAT_KHAU_MANH';"
    sudo mariadb -e "GRANT ALL PRIVILEGES ON qlchitieu_db.* TO 'appuser_117'@'localhost'; FLUSH PRIVILEGES;"

Buoc 3 - Tai ma nguon, cai thu vien Python va nap bang du lieu:
    sudo mkdir -p /opt/app-2324802010117 && sudo chown -R $USER:$USER /opt/app-2324802010117
    git clone [https://github.com/vanson1409/cloud-bai2-2324802010117.git](https://github.com/vanson1409/cloud-bai2-2324802010117.git) /opt/app-2324802010117
    cd /opt/app-2324802010117
    python3 -m venv venv
    ./venv/bin/pip install -r requirements.txt
    mariadb -u appuser_117 -p qlchitieu_db < schema.sql

Buoc 4 - Tao tep bien moi truong .env tu tep mau:
    cp .env.example .env
    nano .env
    chmod 600 .env

Buoc 5 - Cau hinh systemd service, Nginx Reverse Proxy va bat tuong lua UFW:
    sudo ufw default deny incoming
    sudo ufw default allow outgoing
    sudo ufw allow from 192.168.100.0/24 to any port 22 proto tcp
    sudo ufw allow 80/tcp
    sudo ufw enable
