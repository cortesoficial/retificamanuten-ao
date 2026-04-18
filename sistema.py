import tkinter as tk
from tkinter import messagebox, ttk
import os
import urllib.parse
import webbrowser
from datetime import datetime
import pathlib
from PIL import Image, ImageTk 

class SistemaManutencaoFinal:
    def __init__(self, root):
        self.root = root
        self.root.title("REGISTRO DE MANUTENÇÕES RETÍFICAS")
        self.root.geometry("1250x850")
        self.root.configure(bg="#f4f7f6")
        
        self.c_primary = "#1a2a6c"   
        self.c_accent = "#0052D4"    
        self.c_success = "#11998e"   
        self.c_error = "#e74c3c"
        
        self.pasta_atual = pathlib.Path(__file__).parent.absolute()
        self.db_file = os.path.join(self.pasta_atual, "dados_manutencao.db")
        self.logo_path = os.path.join(self.pasta_atual, "logo.png")
        
        self.retifica_sel = tk.StringVar(value="")
        self.grupo_sel = tk.StringVar(value="")
        self.pecas_estados = {"Mancal": False, "Motor": False, "Disco": False}
        
        self.btns_ret = {}
        self.btns_grp = {}
        self.btns_pec = {}
        self.inputs = {}
        self.tree1 = None
        self.tree2 = None

        self.setup_ui()
        self.root.after(200, self.carregar_dados_geral)

    def setup_ui(self):
        header = tk.Frame(self.root, bg=self.c_primary, height=90)
        header.pack(fill="x")
        
        if os.path.exists(self.logo_path):
            try:
                img = Image.open(self.logo_path)
                img = img.resize((60, 60), Image.LANCZOS)
                self.img_logo = ImageTk.PhotoImage(img)
                lbl_logo = tk.Label(header, image=self.img_logo, bg=self.c_primary)
                lbl_logo.pack(side="left", padx=20, pady=10)
            except: pass

        tk.Label(header, text="📑 REGISTRO DE MANUTENÇÕES RETÍFICAS", font=("Segoe UI", 18, "bold"), 
                 bg=self.c_primary, fg="white").pack(pady=20, side="left")
        
        tk.Label(header, text=f"SISTEMA DE GESTÃO\n{datetime.now().strftime('%d/%m/%Y')}", 
                 font=("Segoe UI", 9, "bold"), bg=self.c_primary, fg="#dcdde1", justify="right").pack(side="right", padx=30)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)

        self.tab_cad = tk.Frame(self.notebook, bg="#f4f7f6")
        self.tab_r1 = tk.Frame(self.notebook, bg="#f4f7f6")
        self.tab_r2 = tk.Frame(self.notebook, bg="#f4f7f6")

        self.notebook.add(self.tab_cad, text=" 📝 LANÇAR DADOS ")
        self.notebook.add(self.tab_r1, text=" 🏭 RETÍFICA 1 ")
        self.notebook.add(self.tab_r2, text=" 🏭 RETÍFICA 2 ")

        self.montar_aba_cadastro()
        self.tree1 = self.montar_aba_relatorio(self.tab_r1, "Retífica 1")
        self.tree2 = self.montar_aba_relatorio(self.tab_r2, "Retífica 2")

    def montar_aba_cadastro(self):
        container = tk.Frame(self.tab_cad, bg="white", highlightthickness=1, highlightbackground="#dcdde1")
        container.pack(fill="x", padx=40, pady=20)
        f_sel = tk.Frame(container, bg="white"); f_sel.pack(fill="x", pady=10)
        for tit, lista, var, dic in [("RETÍFICA", ["Retífica 1", "Retífica 2"], "ret", self.btns_ret), 
                                     ("GRUPO", ["Grupo 1", "Grupo 2"], "grp", self.btns_grp)]:
            f = tk.Frame(f_sel, bg="white"); f.pack(side="left", expand=True)
            tk.Label(f, text=tit, font=("Segoe UI", 9, "bold"), bg="white").pack(pady=5)
            for item in lista:
                cmd = lambda x=item, v=var: self.click_opcao(x, v)
                btn = tk.Button(f, text=item, width=18, bg="#ecf0f1", relief="flat", command=cmd)
                btn.pack(pady=3, ipady=3); dic[item] = btn

        f_pec = tk.Frame(self.tab_cad, bg="white", highlightthickness=1, highlightbackground="#dcdde1")
        f_pec.pack(fill="x", padx=40, pady=5)
        tk.Label(f_pec, text="COMPONENTES", font=("Segoe UI", 9, "bold"), bg="white").pack(pady=5)
        fp = tk.Frame(f_pec, bg="white"); fp.pack(pady=10)
        for p in self.pecas_estados.keys():
            btn = tk.Button(fp, text=f"⬜ {p}", width=15, font=("Segoe UI", 10, "bold"), bg="#ecf0f1", relief="flat", command=lambda x=p: self.click_pec(x))
            btn.pack(side="left", padx=10, ipady=5); self.btns_pec[p] = btn

        f_txt = tk.Frame(self.tab_cad, bg="white", highlightthickness=1, highlightbackground="#dcdde1")
        f_txt.pack(fill="x", padx=40, pady=10)
        for lb, attr in [("Nº MOTOR", "serie"), ("MECÂNICO", "mec"), ("OBSERVAÇÃO", "obs")]:
            f = tk.Frame(f_txt, bg="white"); f.pack(side="left", expand=True, padx=15, pady=15)
            tk.Label(f, text=lb, font=("Segoe UI", 8, "bold"), bg="white").pack(anchor="w")
            e = tk.Entry(f, font=("Segoe UI", 11), bg="#f9f9f9", relief="solid", bd=1); e.pack(fill="x", ipady=3); self.inputs[attr] = e

        tk.Button(self.tab_cad, text="💾 SALVAR REGISTRO", font=("Segoe UI", 12, "bold"), 
                  bg=self.c_success, fg="white", relief="flat", command=self.salvar).pack(fill="x", padx=40, pady=15, ipady=12)

    def montar_aba_relatorio(self, tab, nome_ret):
        f_top = tk.Frame(tab, bg="white", highlightthickness=1, highlightbackground="#dcdde1")
        f_top.pack(fill="x", padx=20, pady=10)
        tk.Label(f_top, text="MÊS/ANO:", font=("Segoe UI", 8, "bold"), bg="white").pack(side="left", padx=15, pady=15)
        ent_mes = tk.Entry(f_top, font=("Segoe UI", 11), width=10); ent_mes.insert(0, datetime.now().strftime("%m/%Y")); ent_mes.pack(side="left")

        cols = ("ID", "Data", "Grupo", "Componentes", "Motor Nº", "Mecânico", "Observação")
        tree = ttk.Treeview(tab, columns=cols, show="headings")
        for c in cols: tree.heading(c, text=c.upper()); tree.column(c, width=120, anchor="center")
        tree.column("ID", width=0, stretch=tk.NO) 
        tree.column("Observação", width=300, anchor="w")
        tree.pack(fill="both", expand=True, padx=20)

        f_btns = tk.Frame(tab, bg="#f4f7f6")
        f_btns.pack(fill="x", padx=20, pady=15)
        tk.Button(f_btns, text="📄 GERAR RELATÓRIO PDF", bg=self.c_primary, fg="white", font="bold", command=lambda: self.gerar_relatorio_pro(nome_ret, ent_mes.get())).pack(side="left", padx=5, ipady=5)
        tk.Button(f_btns, text="🗑️ EXCLUIR", bg=self.c_error, fg="white", font="bold", command=lambda: self.excluir_registro(tree)).pack(side="left", padx=5, ipady=5)
        return tree

    def gerar_relatorio_pro(self, ret, mes):
        dados = []
        if os.path.exists(self.db_file):
            with open(self.db_file, "r", encoding="utf-8") as f:
                for l in f:
                    d = l.strip().split("|")
                    if d[2] == ret and mes in d[1]: dados.append(d)
        
        logo_uri = pathlib.Path(self.logo_path).as_uri()
        img_tag = f'<img src="{logo_uri}" height="80">' if os.path.exists(self.logo_path) else ""

        nome_arq = os.path.join(self.pasta_atual, f"Relatorio_{ret.replace(' ','_')}.html")
        with open(nome_arq, "w", encoding="utf-8") as f:
            f.write(f"""
            <html><head><meta charset='utf-8'><style>
                body {{ font-family: 'Segoe UI', Arial; margin: 40px; color: #333; }}
                .header {{ display: flex; align-items: center; border-bottom: 3px solid {self.c_primary}; padding-bottom: 20px; }}
                .logo {{ width: 20%; }}
                .titulo {{ width: 80%; text-align: right; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th {{ background: {self.c_primary}; color: white; padding: 12px; font-size: 11px; text-transform: uppercase; }}
                td {{ padding: 10px; border-bottom: 1px solid #ddd; text-align: center; font-size: 12px; }}
                tr:nth-child(even) {{ background: #f8f9fa; }}
                .footer {{ margin-top: 40px; text-align: center; font-size: 10px; color: #888; border-top: 1px solid #eee; padding-top: 20px; }}
            </style></head><body>
                <div class='header'>
                    <div class='logo'>{img_tag}</div>
                    <div class='titulo'>
                        <h1 style='margin:0; color:{self.c_primary}'>RELATÓRIO DE MANUTENÇÃO</h1>
                        <p style='margin:5px 0'><b>UNIDADE:</b> {ret.upper()} | <b>COMPETÊNCIA:</b> {mes}</p>
                    </div>
                </div>
                <table><tr><th>DATA</th><th>GRUPO</th><th>COMPONENTES</th><th>Nº MOTOR</th><th>MECÂNICO</th><th>OBSERVAÇÕES</th></tr>
            """)
            for d in dados:
                f.write(f"<tr><td>{d[1]}</td><td>{d[3]}</td><td>{d[4]}</td><td>{d[5]}</td><td>{d[7]}</td><td>{d[6]}</td></tr>")
            f.write(f"</table><div class='footer'>Relatório Gerado Automaticamente em {datetime.now().strftime('%d/%m/%Y %H:%M')}</div></body></html>")
        webbrowser.open(f"file:///{os.path.abspath(nome_arq)}")

    def salvar(self):
        pecas = [p for p, v in self.pecas_estados.items() if v]
        if not self.retifica_sel.get() or not pecas or not self.inputs['serie'].get():
            messagebox.showwarning("Aviso", "Preencha os campos obrigatórios!"); return
        id_reg = datetime.now().strftime('%Y%m%d%H%M%S')
        data_reg = datetime.now().strftime('%d/%m/%Y')
        linha = f"{id_reg}|{data_reg}|{self.retifica_sel.get()}|{self.grupo_sel.get()}|{', '.join(pecas)}|{self.inputs['serie'].get()}|{self.inputs['obs'].get()}|{self.inputs['mec'].get()}\n"
        with open(self.db_file, "a", encoding="utf-8") as f: f.write(linha)
        messagebox.showinfo("OK", "Salvo!"); self.limpar(); self.carregar_dados_geral()

    def carregar_dados_geral(self):
        for t in [self.tree1, self.tree2]:
            for i in t.get_children(): t.delete(i)
        if os.path.exists(self.db_file):
            with open(self.db_file, "r", encoding="utf-8") as f:
                for l in f:
                    d = l.strip().split("|")
                    if len(d) >= 8:
                        target = self.tree1 if d[2] == "Retífica 1" else self.tree2
                        target.insert("", "end", values=(d[0], d[1], d[3], d[4], d[5], d[7], d[6]))

    def excluir_registro(self, tree):
        sel = tree.selection()
        if not sel: return
        if messagebox.askyesno("Confirmar", "Excluir registro permanentemente?"):
            id_del = tree.item(sel)['values'][0]
            linhas_novas = []
            with open(self.db_file, "r", encoding="utf-8") as f:
                for l in f:
                    if not l.startswith(str(id_del)): linhas_novas.append(l)
            with open(self.db_file, "w", encoding="utf-8") as f: f.writelines(linhas_novas)
            self.carregar_dados_geral()

    def click_opcao(self, item, tipo):
        dic = self.btns_ret if tipo == "ret" else self.btns_grp
        var = self.retifica_sel if tipo == "ret" else self.grupo_sel
        for b in dic.values(): b.config(bg="#ecf0f1", fg="black")
        dic[item].config(bg=self.c_accent, fg="white"); var.set(item)

    def click_pec(self, n):
        self.pecas_estados[n] = not self.pecas_estados[n]
        self.btns_pec[n].config(text=f"✅ {n}" if self.pecas_estados[n] else f"⬜ {n}",
                                bg=self.c_success if self.pecas_estados[n] else "#ecf0f1", fg="white" if self.pecas_estados[n] else "black")

    def limpar(self):
        for e in self.inputs.values(): e.delete(0, tk.END)
        self.retifica_sel.set(""); self.grupo_sel.set("")
        for p in self.pecas_estados: self.pecas_estados[p] = False
        for b in list(self.btns_ret.values()) + list(self.btns_grp.values()): b.config(bg="#ecf0f1", fg="black")
        for n, b in self.btns_pec.items(): b.config(text=f"⬜ {n}", bg="#ecf0f1", fg="black")

if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaManutencaoFinal(root)
    root.mainloop()