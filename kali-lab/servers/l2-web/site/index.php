<?php
// تطبيق ضعيف عمداً: SQL Injection في تسجيل الدخول
$msg = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $db = @new mysqli('10.20.20.30', 'webapp', 'webpass', 'shop');
  if ($db->connect_error) { $msg = 'خطأ اتصال بقاعدة البيانات'; }
  else {
    $u = $_POST['user'] ?? ''; $p = $_POST['pass'] ?? '';
    $q = "SELECT id,username FROM users WHERE username='$u' AND password=MD5('$p')";
    $r = @$db->query($q);
    if ($r === false) { $msg = 'SQL error: ' . $db->error; }   // تسريب الأخطاء مقصود
    elseif ($r->num_rows > 0) { $msg = 'تم تسجيل الدخول: ' . htmlspecialchars($r->fetch_assoc()['username']); }
    else { $msg = 'بيانات خاطئة'; }
  }
}
?><!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>بوابة الموظفين</title></head><body>
<h2>بوابة الموظفين</h2><form method="post"><input name="user" placeholder="المستخدم"> <input name="pass" type="password" placeholder="كلمة المرور"> <button>دخول</button></form>
<p><?= $msg ?></p><p><a href="ping.php?host=127.0.0.1">فحص الاتصال</a></p></body></html>
