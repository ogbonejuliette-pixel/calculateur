import tkinter as tk
import customtkinter as ctk
import sympy as sp
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime

# Configuration du style graphique de CustomTkinter
ctk.set_appearance_mode("white")
ctk.set_default_color_theme("blue")


class PolynomialStudioPremium(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Tp du groupe 31")
        self.geometry("1350x900")  # Correction de la syntaxe de la géométrie (x au lieu de ()

        # Variables de calcul (SymPy)
        self.x = sp.Symbol('x')
        self.current_result = None

        # Représentation des polynômes P et Q stockés sous forme de chaînes de caractères
        self.poly_p_str = "0"
        self.poly_q_str = "0"

        # Configuration de la grille principale (Layout)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.create_sidebar()
        self.create_main_view()

    def create_sidebar(self):
        # --- PANNEAU GAUCHE (CONTRÔLES & OPTIONS) ---
        self.sidebar = ctk.CTkScrollableFrame(self, width=420, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)

        ctk.CTkLabel(
            self.sidebar, 
            text="GESTIONNAIRE DE POLYNÔMES & OPERATIONS", 
            font=("Segoe UI", 16, "bold"), 
            text_color="#3498db"
        ).pack(pady=15)

        # ==========================================
        # 2. ZONE DE SAISIE ET CONSTRUCTION
        # ==========================================
        box_input = ctk.CTkFrame(self.sidebar)
        box_input.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(box_input, text="SAISIE ET CONSTRUCTION", font=("Segoe UI", 12, "bold")).pack(pady=5)

        # Radio boutons pour choisir la cible (P ou Q)
        self.poly_choice = tk.StringVar(value="P")
        radio_frame = ctk.CTkFrame(box_input, fg_color="transparent")
        radio_frame.pack(pady=5)
        
        r_p = ctk.CTkRadioButton(radio_frame, text="Modifier P(x)", variable=self.poly_choice, value="P", text_color="#3498db")
        r_q = ctk.CTkRadioButton(radio_frame, text="Modifier Q(x)", variable=self.poly_choice, value="Q", text_color="#e67e22")
        r_p.grid(row=0, column=0, padx=15)
        r_q.grid(row=0, column=1, padx=15)

        # Grille pour Coeff et Degré
        entry_grid = ctk.CTkFrame(box_input, fg_color="transparent")
        entry_grid.pack(pady=5, padx=10)

        ctk.CTkLabel(entry_grid, text="Coeff :").grid(row=0, column=0, padx=5)
        self.coeff_entry = ctk.CTkEntry(entry_grid, width=70, justify="center")
        self.coeff_entry.grid(row=0, column=1, padx=5)
        self.coeff_entry.insert(0, "2")

        ctk.CTkLabel(entry_grid, text="Degré :").grid(row=0, column=2, padx=5)
        self.deg_entry = ctk.CTkEntry(entry_grid, width=70, justify="center")
        self.deg_entry.grid(row=0, column=3, padx=5)
        self.deg_entry.insert(0, "1")

        # Bouton Ajouter le monôme
        btn_add_monome = ctk.CTkButton(
            box_input, text="Ajouter le monôme", fg_color="#2ecc71", hover_color="#27ae60",
            font=("Segoe UI", 12, "bold"), command=self.ajouter_monome
        )
        btn_add_monome.pack(pady=10, padx=20, fill="x")

        # Remplacement direct complet
        ctk.CTkLabel(box_input, text="Ou édition directe de la formule :", font=("Segoe UI", 11, "italic")).pack(pady=(5, 0))
        self.direct_entry = ctk.CTkEntry(box_input, placeholder_text="Ex: x**3 - 5*x + 2")
        self.direct_entry.pack(pady=5, padx=15, fill="x")
        
        btn_replace = ctk.CTkButton(box_input, text="Remplacer le polynôme sélectionné", command=self.remplacer_polynome)
        btn_replace.pack(pady=(0, 10), padx=20, fill="x")

        # ==========================================
        # 3. BORNES D'INTÉGRATION ET ÉVALUATION
        # ==========================================
        box_params = ctk.CTkFrame(self.sidebar)
        box_params.pack(fill="x", padx=10, pady=5)

        # Bornes d'intégration
        ctk.CTkLabel(box_params, text="Bornes d'intégration [a, b] :", font=("Segoe UI", 11, "bold")).pack(pady=5)
        bounds_frame = ctk.CTkFrame(box_params, fg_color="transparent")
        bounds_frame.pack(pady=5)
        
        ctk.CTkLabel(bounds_frame, text="a =").grid(row=0, column=0, padx=2)
        self.entry_a = ctk.CTkEntry(bounds_frame, width=60, justify="center")
        self.entry_a.grid(row=0, column=1, padx=5)
        self.entry_a.insert(0, "-2")

        ctk.CTkLabel(bounds_frame, text="b =").grid(row=0, column=2, padx=2)
        self.entry_b = ctk.CTkEntry(bounds_frame, width=60, justify="center")
        self.entry_b.grid(row=0, column=3, padx=5)
        self.entry_b.insert(0,  "2")

        # Évaluation en un point x
        eval_frame = ctk.CTkFrame(box_params, fg_color="transparent")
        eval_frame.pack(pady=10, fill="x", padx=10)
        
        ctk.CTkLabel(eval_frame, text="Évaluer en x =").grid(row=0, column=0, padx=5)
        self.x_entry = ctk.CTkEntry(eval_frame, width=60, justify="center")
        self.x_entry.grid(row=0, column=1, padx=5)
        self.x_entry.insert(0, "2")

        btn_eval = ctk.CTkButton(eval_frame, text="Calculer P(x) & Q(x)", width=140, command=self.evaluer_en_x)
        btn_eval.grid(row=0, column=2, padx=5)

        # ==========================================
        # 4. OPTIONS DES OPÉRATIONS
        # ==========================================
        ctk.CTkLabel(self.sidebar, text="OPÉRATIONS ÉLÉMENTAIRES", font=("Segoe UI", 11, "bold"), text_color="gray").pack(pady=(10, 2))
        ops_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        ops_frame.pack(fill="x", padx=10)

        ops = [
            ("Somme (P + Q)", self.calc_sum), 
            ("Différence (P - Q)", self.calc_sub), 
            ("Produit (P × Q)", self.calc_mul), 
            ("Division (P ÷ Q)", self.calc_div),
        ]
        for i, (text, cmd) in enumerate(ops):
            btn = ctk.CTkButton(ops_frame, text=text, command=cmd, width=170, font=("Segoe UI", 12, "bold"))
            btn.grid(row=i//2, column=i%2, padx=10, pady=5)

        # Calculs Avancés
        ctk.CTkLabel(self.sidebar, text="CALCULS AVANCÉS", font=("Segoe UI", 11, "bold"), text_color="gray").pack(pady=(10, 2))
        
        ctk.CTkButton(self.sidebar, text="∫ P(x) dx (Intégrale)", fg_color="#9b59b6", hover_color="#8e44ad", command=lambda: self.calc_integral("p")).pack(pady=3, padx=20, fill="x")
        ctk.CTkButton(self.sidebar, text="∫ Q(x) dx (Intégrale)", fg_color="#8e44ad", hover_color="#713391", command=lambda: self.calc_integral("q")).pack(pady=3, padx=20, fill="x")
        ctk.CTkButton(self.sidebar, text="Analyse complète de P(x)", fg_color="#16a085", hover_color="#117a65", command=self.analyse_polynomiale).pack(pady=5, padx=20, fill="x")

        # Visualisation Graphique
        ctk.CTkLabel(self.sidebar, text="VISUALISATION GRAPHIQUE", font=("Segoe UI", 11, "bold"), text_color="gray").pack(pady=(10, 2))
        
        # Toutes les fonctions appellent désormais plot_expr() qui gère l'affichage global simultané
        ctk.CTkButton(self.sidebar, text="Mettre à jour le graphique global", fg_color="#3498db", hover_color="#2980b9", command=self.plot_expr).pack(pady=3, padx=20, fill="x")

        # Section Outils du bas
        ctk.CTkButton(self.sidebar, text="Réinitialiser Tout", fg_color="#c0392b", hover_color="#a93226", command=self.reset_all).pack(pady=(15, 5), padx=20, fill="x")

    def create_main_view(self):
        # --- PANNEAU DROIT ---
        self.main_view = ctk.CTkFrame(self, fg_color="#1a1a1a")
        self.main_view.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        # 1. Zone du haut : Statut dynamique
        status_frame = ctk.CTkFrame(self.main_view, fg_color="#262626")
        status_frame.pack(fill="x", padx=15, pady=10)
        status_frame.columnconfigure(0, weight=1)
        status_frame.columnconfigure(1, weight=1)

        # Affichage P(x)
        frame_p = ctk.CTkFrame(status_frame, fg_color="#1e272e", border_width=1, border_color="#3498db")
        frame_p.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(frame_p, text="Polynôme Actuel P(x) :", font=("Segoe UI", 11, "bold"), text_color="#3498db").pack(anchor="w", padx=10, pady=2)
        self.lbl_p = ctk.CTkLabel(frame_p, text=f"P(x) = {self.poly_p_str}", font=("Consolas", 14, "bold"), text_color="white")
        self.lbl_p.pack(pady=5, padx=10)

        # Affichage Q(x)
        frame_q = ctk.CTkFrame(status_frame, fg_color="#1e272e", border_width=1, border_color="#e67e22")
        frame_q.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        ctk.CTkLabel(frame_q, text="Polynôme Actuel Q(x) :", font=("Segoe UI", 11, "bold"), text_color="#e67e22").pack(anchor="w", padx=10, pady=2)
        self.lbl_q = ctk.CTkLabel(frame_q, text=f"Q(x) = {self.poly_q_str}", font=("Consolas", 14, "bold"), text_color="white")
        self.lbl_q.pack(pady=5, padx=10)

        # 2. Zone du milieu : Le graphique Matplotlib
        graph_container = ctk.CTkFrame(self.main_view, fg_color="#1a1a1a")
        graph_container.pack(fill="both", expand=True, padx=15, pady=5)

        self.fig, self.ax = plt.subplots(figsize=(6, 4), facecolor='#1a1a1a')
        self.setup_axes()
        self.canvas = FigureCanvasTkAgg(self.fig, master=graph_container)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)

        # 3. Zone du bas : Le terminal d'historique
        logs_frame = ctk.CTkFrame(self.main_view, fg_color="#222222")
        logs_frame.pack(fill="x", padx=15, pady=(5, 15))
        
        ctk.CTkLabel(logs_frame, text=" Historique & Résultats Détaillés ", font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=10, pady=2)
        self.output = ctk.CTkTextbox(logs_frame, height=150, font=("Consolas", 11), fg_color="#141414")
        self.output.pack(pady=5, padx=10, fill="x")
        self.output.insert("end", "[Système] Moteur algébrique prêt. Polynômes initialisés par défaut.\n")

    def setup_axes(self):
        self.ax.set_facecolor('#1a1a1a')
        self.ax.grid(True, alpha=0.15, color="white", linestyle="--")
        for spine in self.ax.spines.values(): 
            spine.set_color('#555555')
        self.ax.tick_params(colors='white', labelsize=10)
        self.ax.axhline(0, color='white', linewidth=0.8, alpha=0.7)
        self.ax.axvline(0, color='white', linewidth=0.8, alpha=0.7)

    def log_result(self, title, expr, details=""):
        now = datetime.now().strftime("%H:%M:%S")
        self.output.insert("end", f"\n{'-'*50}\n[{now}] {title}\n→ {expr}\n")
        if details: 
            self.output.insert("end", f"{details}\n")
        self.output.see("end")
        self.current_result = expr

    def parse_polynomials(self):
        try:
            p = sp.sympify(self.poly_p_str)
            q = sp.sympify(self.poly_q_str)
            return p, q
        except Exception as e:
            self.output.insert("end", f"\n[!] Erreur d'interprétation des polynômes : {e}\n")
            return None, None

    # ---- MOTEUR DE MISE À JOUR & EDITION ----
    def ajouter_monome(self):
        try:
            coeff = float(sp.sympify(self.coeff_entry.get()))
            degre = int(self.deg_entry.get())
            sign = "+" if coeff >= 0 else ""
            monome_str = f"{sign}{coeff}*x**{degre}"

            if self.poly_choice.get() == "P":
                old_expr = sp.sympify(self.poly_p_str)
                new_expr = sp.simplify(f"{old_expr} {monome_str}")
                self.poly_p_str = str(new_expr)
                self.lbl_p.configure(text=f"P(x) = {self.poly_p_str}")
                self.log_result("Modification P(x) [Ajout monôme]", new_expr)
            else:
                old_expr = sp.sympify(self.poly_q_str)
                new_expr = sp.simplify(f"{old_expr} {monome_str}")
                self.poly_q_str = str(new_expr)
                self.lbl_q.configure(text=f"Q(x) = {self.poly_q_str}")
                self.log_result("Modification Q(x) [Ajout monôme]", new_expr)
            self.plot_expr()
        except Exception as e:
            self.output.insert("end", f"\n[!] Erreur ajout monôme : {e}\n")

    def remplacer_polynome(self):
        text = self.direct_entry.get()
        if not text:
            return
        try:
            verified_expr = sp.sympify(text)
            if self.poly_choice.get() == "P":
                self.poly_p_str = str(verified_expr)
                self.lbl_p.configure(text=f"P(x) = {self.poly_p_str}")
                self.log_result("Remplacement complet de P(x)", verified_expr)
            else:
                self.poly_q_str = str(verified_expr)
                self.lbl_q.configure(text=f"Q(x) = {self.poly_q_str}")
                self.log_result("Remplacement complet de Q(x)", verified_expr)
            self.plot_expr()
        except Exception as e:
            self.output.insert("end", f"\n[!] Formule invalide : {e}\n")

    # ---- FONCTIONS MATHÉMATIQUES ----
    def evaluer_en_x(self):
        p, q = self.parse_polynomials()
        if p is None: return
        try:
            val_x = float(sp.sympify(self.x_entry.get()))
            res_p = p.subs(self.x, val_x)
            res_q = q.subs(self.x, val_x)
            self.log_result(f"ÉVALUATION au point x = {val_x}", f"P({val_x}) = {float(res_p):.4f}", f"Q({val_x}) = {float(res_q):.4f}")
        except Exception as e:
            self.output.insert("end", f"\n[!] Erreur évaluation : {e}\n")

    def calc_sum(self):
        p, q = self.parse_polynomials()
        if p is not None: 
            self.log_result("OPÉRATION : SOMME [P(x) + Q(x)]", sp.simplify(p + q))
            self.plot_expr()

    def calc_sub(self):
        p, q = self.parse_polynomials()
        if p is not None: 
            self.log_result("OPÉRATION : DIFFÉRENCE [P(x) - Q(x)]", sp.simplify(p - q))
            self.plot_expr()

    def calc_mul(self):
        p, q = self.parse_polynomials()
        if p is not None: 
            self.log_result("OPÉRATION : PRODUIT [P(x) × Q(x)]", sp.expand(p * q))
            self.plot_expr()

    def calc_div(self):
        p, q = self.parse_polynomials()
        if p is not None:
            if q == 0:
                self.output.insert("end", "\n[!] Erreur : Division par zéro impossible.\n")
                return
            quot, rest = sp.div(p, q, domain='QQ')
            self.log_result("OPÉRATION : DIVISION EUCLIDIENNE", f"Quotient = {quot}", f"Reste = {rest}")
            self.plot_expr()

    def calc_integral(self, target):
        p, q = self.parse_polynomials()
        expr, title = None, ""

        if target == "p" and p is not None: expr, title = p, "P(x)"
        elif target == "q" and q is not None: expr, title = q, "Q(x)"

        if expr is not None:
            try:
                indefinite = sp.integrate(expr, self.x)
                details = f"Primitive F(x) = {sp.expand(indefinite)} + C\nDérivée f'(x) = {sp.diff(expr, self.x)}"
                
                try:
                    a_val = sp.sympify(self.entry_a.get())
                    b_val = sp.sympify(self.entry_b.get())
                    definite_val = sp.integrate(expr, (self.x, a_val, b_val))
                    details += f"\nIntégrale définie sur [{a_val}, {b_val}] :\nValeur exacte = {definite_val}\nValeur approx = {float(definite_val):.4f}"
                except:
                    details += "\n(Bornes d'intégration absentes ou invalides : calcul d'aire ignoré)"

                self.log_result(f"ANALYSE INTÉGRALE DE {title}", expr, details)
                self.current_result = expr
                self.plot_expr(shade_target=target)  # Colore l'aire de la fonction ciblée
            except Exception as e:
                self.output.insert("end", f"\n[!] Échec analyse intégrale : {e}\n")

    def analyse_polynomiale(self):
        p, _ = self.parse_polynomials()
        if p is not None:
            details = []
            try:
                racines = sp.solve(p, self.x)
                details.append(f"Racines trouvées : {racines}")
            except: 
                details.append("Racines : Calcul exact impossible algébriquement.")
            
            try:
                dp = sp.diff(p, self.x)
                pts_critiques = sp.solve(dp, self.x)
                details.append(f"Points critiques (f'(x)=0) aux abscisses x = {pts_critiques}")
            except: 
                pass
            
            self.log_result("ANALYSE COMPLÈTE DE P(x)", p, "\n".join(details))
            self.plot_expr()

    # ---- ENGINE DE VISUALISATION (MATPLOTLIB COMPACT ET SIMULTANÉ) ----
    def plot_expr(self, shade_target=None):
        p, q = self.parse_polynomials()
        if p is None or q is None: 
            return

        self.ax.clear()
        self.setup_axes()
        
        x_vals = np.linspace(-5, 5, 400) # Échelle synchronisée avec le premier programme

        try:
            # 1. Tracé de P(x)
            f_p = sp.lambdify(self.x, p, 'numpy')
            try:
                y_p = f_p(x_vals)
                if isinstance(y_p, (int, float, np.number)): y_p = np.full_like(x_vals, y_p)
            except:
                y_p = np.full_like(x_vals, float(p))
            self.ax.plot(x_vals, y_p, label="P(x)", color="#3498db", linewidth=2)

            # 2. Tracé de Q(x)
            f_q = sp.lambdify(self.x, q, 'numpy')
            try:
                y_q = f_q(x_vals)
                if isinstance(y_q, (int, float, np.number)): y_q = np.full_like(x_vals, y_q)
            except:
                y_q = np.full_like(x_vals, float(q))
            self.ax.plot(x_vals, y_q, label="Q(x)", color="#e67e22", linewidth=2)

            # 3. Tracé du Dernier Résultat d'opération (si existant)
            if self.current_result is not None:
                try:
                    f_res = sp.lambdify(self.x, self.current_result, 'numpy')
                    try:
                        y_res = f_res(x_vals)
                        if isinstance(y_res, (int, float, np.number)): y_res = np.full_like(x_vals, y_res)
                    except:
                        y_res = np.full_like(x_vals, float(self.current_result))
                    self.ax.plot(x_vals, y_res, label="Résultat", color="#2ecc71", linewidth=3, linestyle="--")
                except:
                    pass

            # 4. Remplissage de l'aire géométrique (Intégrale) si demandée
            if shade_target is not None:
                try:
                    a_lim = float(sp.sympify(self.entry_a.get()))
                    b_lim = float(sp.sympify(self.entry_b.get()))
                    x_shade = np.linspace(a_lim, b_lim, 200)
                    
                    expr_shade = p if shade_target == "p" else q
                    color_shade = "#3498db" if shade_target == "p" else "#e67e22"
                    f_shade = sp.lambdify(self.x, expr_shade, 'numpy')
                    
                    try:
                        y_shade = f_shade(x_shade)
                        if isinstance(y_shade, (int, float, np.number)): y_shade = np.full_like(x_shade, y_shade)
                    except:
                        y_shade = np.full_like(x_shade, float(expr_shade))
                        
                    self.ax.fill_between(x_shade, y_shade, 0, color=color_shade, alpha=0.25, label=f"Aire [{a_lim}, {b_lim}]")
                except:
                    pass

            self.ax.legend(facecolor='#1a1a1a', edgecolor='white', labelcolor='white')
            self.ax.set_title("Comparaison des Courbes", color="white", fontsize=14)
            self.canvas.draw()
        except Exception as e:
            self.output.insert("end", f"\n[!] Erreur de rendu graphique : {e}\n")

    def reset_all(self):
        self.poly_p_str = "3*x**2 + 5*x - 2"
        self.poly_q_str = "0"
        self.current_result = None
        self.lbl_p.configure(text=f"P(x) = {self.poly_p_str}")
        self.lbl_q.configure(text=f"Q(x) = {self.poly_q_str}")
        self.output.delete("1.0", "end")
        self.output.insert("end", "[Système] Application réinitialisée avec les paramètres d'usine.\n")
        self.plot_expr()


if __name__ == "__main__":
    app = PolynomialStudioPremium()
    app.mainloop()