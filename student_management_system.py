import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import sqlite3
from datetime import datetime

class StudentManagementSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("学生管理系统")
        self.root.geometry("900x600")
        self.root.minsize(800, 500)
        
        # 设置中文字体
        self.style = ttk.Style()
        self.style.configure("Treeview", font=("SimHei", 10))
        self.style.configure("Treeview.Heading", font=("SimHei", 12, "bold"))
        
        # 数据存储 - 数据库设置
        self.db_file = "students.db"
        self.conn = None
        self.cursor = None
        self.init_database()
        
        # 加载数据
        self.students = self.load_data()
        
        # 创建界面
        self.create_widgets()
        
        # 刷新表格数据
        self.refresh_table()
    
    def init_database(self):
        """初始化数据库，创建连接和学生表"""
        try:
            # 创建数据库连接
            self.conn = sqlite3.connect(self.db_file)
            self.cursor = self.conn.cursor()
            
            # 创建学生表（如果不存在）
            self.cursor.execute('''
                CREATE TABLE IF NOT EXISTS students (
                    id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    gender TEXT NOT NULL,
                    age INTEGER NOT NULL,
                    class TEXT,
                    phone TEXT,
                    email TEXT,
                    address TEXT,
                    registration_date TEXT NOT NULL
                )
            ''')
            self.conn.commit()
        except sqlite3.Error as e:
            messagebox.showerror("数据库错误", f"初始化数据库失败: {str(e)}")
    
    def load_data(self):
        """从数据库加载学生数据"""
        students = []
        try:
            if self.cursor:
                self.cursor.execute("SELECT * FROM students")
                rows = self.cursor.fetchall()
                for row in rows:
                    student = {
                        "id": row[0],
                        "name": row[1],
                        "gender": row[2],
                        "age": row[3],
                        "class": row[4],
                        "phone": row[5],
                        "email": row[6],
                        "address": row[7],
                        "registration_date": row[8]
                    }
                    students.append(student)
        except sqlite3.Error as e:
            messagebox.showerror("数据库错误", f"加载数据失败: {str(e)}")
        return students
    
    def save_data(self):
        """保存学生数据到数据库"""
        # 注意：这个方法现在不再直接使用，因为我们会在每个操作后立即保存到数据库
        # 但保留这个方法以保持向后兼容性
        return True
        
    def add_student_to_db(self, student):
        """将学生添加到数据库"""
        try:
            if self.cursor:
                self.cursor.execute(
                    "INSERT INTO students (id, name, gender, age, class, phone, email, address, registration_date) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
                    (student["id"], student["name"], student["gender"], student["age"], student["class"],
                     student["phone"], student["email"], student["address"], student["registration_date"])
                )
                self.conn.commit()
                return True
        except sqlite3.IntegrityError:
            messagebox.showerror("错误", "学号已存在")
        except sqlite3.Error as e:
            messagebox.showerror("数据库错误", f"添加学生失败: {str(e)}")
        return False
        
    def update_student_in_db(self, student_id, updated_student):
        """更新数据库中的学生信息"""
        try:
            if self.cursor:
                self.cursor.execute(
                    "UPDATE students SET name=?, gender=?, age=?, class=?, phone=?, email=?, address=? WHERE id=?",
                    (updated_student["name"], updated_student["gender"], updated_student["age"], updated_student["class"],
                     updated_student["phone"], updated_student["email"], updated_student["address"], student_id)
                )
                self.conn.commit()
                return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            messagebox.showerror("数据库错误", f"更新学生失败: {str(e)}")
        return False
        
    def delete_student_from_db(self, student_id):
        """从数据库中删除学生"""
        try:
            if self.cursor:
                self.cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
                self.conn.commit()
                return self.cursor.rowcount > 0
        except sqlite3.Error as e:
            messagebox.showerror("数据库错误", f"删除学生失败: {str(e)}")
        return False
        
    def search_student_in_db(self, keyword):
        """在数据库中搜索学生"""
        students = []
        try:
            if self.cursor:
                # 创建搜索查询，在所有文本字段中搜索关键词
                search_term = f"%{keyword}%"
                self.cursor.execute('''
                    SELECT * FROM students WHERE 
                    id LIKE ? OR 
                    name LIKE ? OR 
                    gender LIKE ? OR 
                    class LIKE ? OR 
                    phone LIKE ? OR 
                    email LIKE ? OR 
                    address LIKE ?
                ''', (search_term, search_term, search_term, search_term, search_term, search_term, search_term))
                rows = self.cursor.fetchall()
                for row in rows:
                    student = {
                        "id": row[0],
                        "name": row[1],
                        "gender": row[2],
                        "age": row[3],
                        "class": row[4],
                        "phone": row[5],
                        "email": row[6],
                        "address": row[7],
                        "registration_date": row[8]
                    }
                    students.append(student)
        except sqlite3.Error as e:
            messagebox.showerror("数据库错误", f"搜索学生失败: {str(e)}")
        return students
    
    def create_widgets(self):
        """创建界面组件"""
        # 创建顶部按钮区域
        button_frame = ttk.Frame(self.root, padding="10")
        button_frame.pack(fill=tk.X)
        
        # 添加按钮
        add_btn = ttk.Button(button_frame, text="添加学生", command=self.add_student)
        add_btn.pack(side=tk.LEFT, padx=5)
        
        # 修改按钮
        update_btn = ttk.Button(button_frame, text="修改学生", command=self.update_student)
        update_btn.pack(side=tk.LEFT, padx=5)
        
        # 删除按钮
        delete_btn = ttk.Button(button_frame, text="删除学生", command=self.delete_student)
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # 搜索区域
        search_frame = ttk.Frame(button_frame)
        search_frame.pack(side=tk.RIGHT, padx=5)
        
        ttk.Label(search_frame, text="搜索:", font=("SimHei", 10)).pack(side=tk.LEFT)
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=20)
        search_entry.pack(side=tk.LEFT, padx=5)
        
        search_btn = ttk.Button(search_frame, text="查找", command=self.search_student)
        search_btn.pack(side=tk.LEFT)
        
        show_all_btn = ttk.Button(search_frame, text="显示全部", command=self.refresh_table)
        show_all_btn.pack(side=tk.LEFT, padx=5)
        
        # 创建表格区域
        table_frame = ttk.Frame(self.root, padding="10")
        table_frame.pack(fill=tk.BOTH, expand=True)
        
        # 创建滚动条
        scrollbar_y = ttk.Scrollbar(table_frame)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        scrollbar_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        # 创建表格
        columns = ("id", "name", "gender", "age", "class", "phone", "email", "address", "registration_date")
        self.tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)
        
        # 设置列宽和标题
        self.tree.column("id", width=80, anchor=tk.CENTER)
        self.tree.column("name", width=100, anchor=tk.CENTER)
        self.tree.column("gender", width=80, anchor=tk.CENTER)
        self.tree.column("age", width=80, anchor=tk.CENTER)
        self.tree.column("class", width=100, anchor=tk.CENTER)
        self.tree.column("phone", width=120, anchor=tk.CENTER)
        self.tree.column("email", width=150, anchor=tk.CENTER)
        self.tree.column("address", width=150, anchor=tk.CENTER)
        self.tree.column("registration_date", width=120, anchor=tk.CENTER)
        
        # 设置列标题
        self.tree.heading("id", text="学号")
        self.tree.heading("name", text="姓名")
        self.tree.heading("gender", text="性别")
        self.tree.heading("age", text="年龄")
        self.tree.heading("class", text="班级")
        self.tree.heading("phone", text="电话")
        self.tree.heading("email", text="邮箱")
        self.tree.heading("address", text="地址")
        self.tree.heading("registration_date", text="注册日期")
        
        # 绑定滚动条
        scrollbar_y.config(command=self.tree.yview)
        scrollbar_x.config(command=self.tree.xview)
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # 添加右键菜单
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="添加学生", command=self.add_student)
        self.context_menu.add_command(label="修改学生", command=self.update_student)
        self.context_menu.add_command(label="删除学生", command=self.delete_student)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="刷新", command=self.refresh_table)
    
    def show_context_menu(self, event):
        """显示右键菜单"""
        # 选中点击的行
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.tree.focus(item)
        # 显示菜单
        self.context_menu.post(event.x_root, event.y_root)
    
    def refresh_table(self):
        """刷新表格数据"""
        # 重新从数据库加载数据
        self.students = self.load_data()
        
        # 清空表格
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 添加数据到表格
        for student in self.students:
            self.tree.insert("", tk.END, values=(student["id"], student["name"], student["gender"],
                                                student["age"], student["class"], student["phone"],
                                                student["email"], student["address"], student["registration_date"]))
    
    def add_student(self):
        """添加学生信息"""
        # 创建添加窗口
        add_window = tk.Toplevel(self.root)
        add_window.title("添加学生")
        add_window.geometry("500x400")
        add_window.resizable(False, False)
        add_window.grab_set()  # 模态窗口
        
        # 创建表单
        form_frame = ttk.Frame(add_window, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 学号
        ttk.Label(form_frame, text="学号:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, pady=10)
        id_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=id_var, width=30).grid(row=0, column=1, pady=10)
        
        # 姓名
        ttk.Label(form_frame, text="姓名:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, pady=10)
        name_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=name_var, width=30).grid(row=1, column=1, pady=10)
        
        # 性别
        ttk.Label(form_frame, text="性别:", font=("SimHei", 10)).grid(row=2, column=0, sticky=tk.W, pady=10)
        gender_var = tk.StringVar(value="男")
        ttk.Radiobutton(form_frame, text="男", variable=gender_var, value="男").grid(row=2, column=1, sticky=tk.W, pady=10)
        ttk.Radiobutton(form_frame, text="女", variable=gender_var, value="女").grid(row=2, column=1, padx=50, pady=10)
        
        # 年龄
        ttk.Label(form_frame, text="年龄:", font=("SimHei", 10)).grid(row=3, column=0, sticky=tk.W, pady=10)
        age_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=age_var, width=30).grid(row=3, column=1, pady=10)
        
        # 班级
        ttk.Label(form_frame, text="班级:", font=("SimHei", 10)).grid(row=4, column=0, sticky=tk.W, pady=10)
        class_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=class_var, width=30).grid(row=4, column=1, pady=10)
        
        # 电话
        ttk.Label(form_frame, text="电话:", font=("SimHei", 10)).grid(row=5, column=0, sticky=tk.W, pady=10)
        phone_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=phone_var, width=30).grid(row=5, column=1, pady=10)
        
        # 邮箱
        ttk.Label(form_frame, text="邮箱:", font=("SimHei", 10)).grid(row=6, column=0, sticky=tk.W, pady=10)
        email_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=email_var, width=30).grid(row=6, column=1, pady=10)
        
        # 地址
        ttk.Label(form_frame, text="地址:", font=("SimHei", 10)).grid(row=7, column=0, sticky=tk.W, pady=10)
        address_var = tk.StringVar()
        ttk.Entry(form_frame, textvariable=address_var, width=30).grid(row=7, column=1, pady=10)
        
        def save_student():
            """保存学生信息"""
            # 获取表单数据
            id = id_var.get().strip()
            name = name_var.get().strip()
            gender = gender_var.get()
            age = age_var.get().strip()
            class_name = class_var.get().strip()
            phone = phone_var.get().strip()
            email = email_var.get().strip()
            address = address_var.get().strip()
            
            # 验证数据
            if not id:
                messagebox.showerror("错误", "学号不能为空")
                return
            if not name:
                messagebox.showerror("错误", "姓名不能为空")
                return
            if not age.isdigit():
                messagebox.showerror("错误", "年龄必须是数字")
                return
            
            # 检查学号是否已存在
            for student in self.students:
                if student["id"] == id:
                    messagebox.showerror("错误", "学号已存在")
                    return
            
            # 创建学生对象
            student = {
                "id": id,
                "name": name,
                "gender": gender,
                "age": int(age),
                "class": class_name,
                "phone": phone,
                "email": email,
                "address": address,
                "registration_date": datetime.now().strftime("%Y-%m-%d")
            }
            
            # 添加到数据库
            if self.add_student_to_db(student):
                # 更新本地列表
                self.students.append(student)
                messagebox.showinfo("成功", "添加学生成功")
                self.refresh_table()
                add_window.destroy()
        
        # 按钮区域
        button_frame = ttk.Frame(add_window, padding="10")
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="保存", command=save_student).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=add_window.destroy).pack(side=tk.LEFT)
    
    def update_student(self):
        """修改学生信息"""
        # 获取选中的学生
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("警告", "请先选择要修改的学生")
            return
        
        # 获取学生数据
        item = selected_item[0]
        student_id = self.tree.item(item, "values")[0]
        
        # 查找学生
        student_index = -1
        for i, student in enumerate(self.students):
            if student["id"] == student_id:
                student_index = i
                break
        
        if student_index == -1:
            messagebox.showerror("错误", "未找到该学生")
            return
        
        student = self.students[student_index]
        
        # 创建修改窗口
        update_window = tk.Toplevel(self.root)
        update_window.title("修改学生")
        update_window.geometry("500x400")
        update_window.resizable(False, False)
        update_window.grab_set()  # 模态窗口
        
        # 创建表单
        form_frame = ttk.Frame(update_window, padding="20")
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # 学号（不可修改）
        ttk.Label(form_frame, text="学号:", font=("SimHei", 10)).grid(row=0, column=0, sticky=tk.W, pady=10)
        ttk.Label(form_frame, text=student["id"], font=("SimHei", 10)).grid(row=0, column=1, pady=10)
        
        # 姓名
        ttk.Label(form_frame, text="姓名:", font=("SimHei", 10)).grid(row=1, column=0, sticky=tk.W, pady=10)
        name_var = tk.StringVar(value=student["name"])
        ttk.Entry(form_frame, textvariable=name_var, width=30).grid(row=1, column=1, pady=10)
        
        # 性别
        ttk.Label(form_frame, text="性别:", font=("SimHei", 10)).grid(row=2, column=0, sticky=tk.W, pady=10)
        gender_var = tk.StringVar(value=student["gender"])
        ttk.Radiobutton(form_frame, text="男", variable=gender_var, value="男").grid(row=2, column=1, sticky=tk.W, pady=10)
        ttk.Radiobutton(form_frame, text="女", variable=gender_var, value="女").grid(row=2, column=1, padx=50, pady=10)
        
        # 年龄
        ttk.Label(form_frame, text="年龄:", font=("SimHei", 10)).grid(row=3, column=0, sticky=tk.W, pady=10)
        age_var = tk.StringVar(value=str(student["age"]))
        ttk.Entry(form_frame, textvariable=age_var, width=30).grid(row=3, column=1, pady=10)
        
        # 班级
        ttk.Label(form_frame, text="班级:", font=("SimHei", 10)).grid(row=4, column=0, sticky=tk.W, pady=10)
        class_var = tk.StringVar(value=student["class"])
        ttk.Entry(form_frame, textvariable=class_var, width=30).grid(row=4, column=1, pady=10)
        
        # 电话
        ttk.Label(form_frame, text="电话:", font=("SimHei", 10)).grid(row=5, column=0, sticky=tk.W, pady=10)
        phone_var = tk.StringVar(value=student["phone"])
        ttk.Entry(form_frame, textvariable=phone_var, width=30).grid(row=5, column=1, pady=10)
        
        # 邮箱
        ttk.Label(form_frame, text="邮箱:", font=("SimHei", 10)).grid(row=6, column=0, sticky=tk.W, pady=10)
        email_var = tk.StringVar(value=student["email"])
        ttk.Entry(form_frame, textvariable=email_var, width=30).grid(row=6, column=1, pady=10)
        
        # 地址
        ttk.Label(form_frame, text="地址:", font=("SimHei", 10)).grid(row=7, column=0, sticky=tk.W, pady=10)
        address_var = tk.StringVar(value=student["address"])
        ttk.Entry(form_frame, textvariable=address_var, width=30).grid(row=7, column=1, pady=10)
        
        def save_changes():
            """保存修改"""
            # 获取表单数据
            name = name_var.get().strip()
            gender = gender_var.get()
            age = age_var.get().strip()
            class_name = class_var.get().strip()
            phone = phone_var.get().strip()
            email = email_var.get().strip()
            address = address_var.get().strip()
            
            # 验证数据
            if not name:
                messagebox.showerror("错误", "姓名不能为空")
                return
            if not age.isdigit():
                messagebox.showerror("错误", "年龄必须是数字")
                return
            
            # 创建更新后的学生对象
            updated_student = {
                "id": student_id,
                "name": name,
                "gender": gender,
                "age": int(age),
                "class": class_name,
                "phone": phone,
                "email": email,
                "address": address,
                "registration_date": student["registration_date"]
            }
            
            # 更新数据库
            if self.update_student_in_db(student_id, updated_student):
                # 更新本地列表
                self.students[student_index] = updated_student
                messagebox.showinfo("成功", "修改学生信息成功")
                self.refresh_table()
                update_window.destroy()
        
        # 按钮区域
        button_frame = ttk.Frame(update_window, padding="10")
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="保存", command=save_changes).pack(side=tk.LEFT, padx=10)
        ttk.Button(button_frame, text="取消", command=update_window.destroy).pack(side=tk.LEFT)
    
    def delete_student(self):
        """删除学生信息"""
        # 获取选中的学生
        selected_items = self.tree.selection()
        if not selected_items:
            messagebox.showwarning("警告", "请先选择要删除的学生")
            return
        
        # 确认删除
        if messagebox.askyesno("确认", f"确定要删除选中的{len(selected_items)}名学生吗？"):
            # 获取要删除的学生ID
            delete_ids = [self.tree.item(item, "values")[0] for item in selected_items]
            
            # 从数据库中删除每个学生
            deleted_count = 0
            for student_id in delete_ids:
                if self.delete_student_from_db(student_id):
                    deleted_count += 1
            
            # 更新本地列表
            self.students = [student for student in self.students if student["id"] not in delete_ids]
            
            # 显示结果
            messagebox.showinfo("成功", f"已删除{deleted_count}名学生")
            self.refresh_table()
    
    def search_student(self):
        """搜索学生信息"""
        keyword = self.search_var.get().strip().lower()
        if not keyword:
            messagebox.showwarning("警告", "请输入搜索关键词")
            return
        
        # 清空表格
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 从数据库中搜索
        search_results = self.search_student_in_db(keyword)
        
        # 显示搜索结果
        if search_results:
            for student in search_results:
                self.tree.insert("", tk.END, values=(student["id"], student["name"], student["gender"],
                                                    student["age"], student["class"], student["phone"],
                                                    student["email"], student["address"], student["registration_date"]))
        else:
            messagebox.showinfo("提示", "未找到匹配的学生信息")

    def close_database(self):
        """关闭数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None

if __name__ == "__main__":
    root = tk.Tk()
    # 设置中文字体支持
    root.option_add("*Font", ("SimHei", 10))
    app = StudentManagementSystem(root)
    root.mainloop()
    # 程序退出时关闭数据库连接
    app.close_database()