C:\Users\cuizh>psql -V
psql (PostgreSQL) 17.8

C:\Users\cuizh>psql -U postgres
用户 postgres 的口令：

psql (17.8)
输入 "help" 来获取帮助信息.

postgres=#
postgres=#
postgres=# help
您正在使用psql, 这是一种用于访问PostgreSQL的命令行界面.
键入： \copyright 显示发行条款
       \h 显示 SQL 命令的说明
       \? 显示 pgsql 命令的说明
       \g 或者以分号(;)结尾以执行查询
       \q 退出
postgres=# \l
                                                                            数据库列表
   名称    |  拥有者  | 字元编码 | Locale Provider |            校对规则            |             Ctype              | Locale | ICU Rules |       存取权限
-----------+----------+----------+-----------------+--------------------------------+--------------------------------+--------+-----------+-----------------------
 postgres  | postgres | UTF8     | libc            | Chinese (Simplified)_China.936 | Chinese (Simplified)_China.936 |        |           |
 template0 | postgres | UTF8     | libc            | Chinese (Simplified)_China.936 | Chinese (Simplified)_China.936 |        |           | =c/postgres          +
           |          |          |                 |                                |                                |        |           | postgres=CTc/postgres
 template1 | postgres | UTF8     | libc            | Chinese (Simplified)_China.936 | Chinese (Simplified)_China.936 |        |           | =c/postgres          +
           |          |          |                 |                                |                                |        |           | postgres=CTc/postgres
(3 行记录)


postgres=#