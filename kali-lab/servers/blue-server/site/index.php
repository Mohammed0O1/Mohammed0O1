<?php
// موقع تعليمي ضعيف عمداً: ثغرة LFI في الباراميتر page
$page = $_GET['page'] ?? 'home.php';
?><!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>شركة النور - الخادم الداخلي</title></head>
<body><h1>شركة النور</h1>
<nav><a href="?page=home.php">الرئيسية</a> | <a href="?page=about.php">من نحن</a></nav><hr>
<?php include($page); ?>
</body></html>
