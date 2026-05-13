#sistema cadastro
from PyQt5 import uic, QtWidgets
from reportlab.pdfgen import canvas
import pymysql, os, sys

DB_CONFIG = {
    "host": "localhost",
    "user": "root", 
    "password": "",              
    "database": "sistemaprodutos",
    "charset": "utf8mb4",
    "cursorclass": pymysql.cursors.Cursor,  
    "autocommit": False,        
}


def get_connection():
    """Abre uma conexão usando PyMySQL para conectar ao BD."""
    try:
        conn = pymysql.connect(**DB_CONFIG)
        return conn
    except Exception as e:
        print(f"[ERRO CONEXÃO] {e}")
        return None
    

def funcao_cadastrar():
    """Cadastrar produtos"""
    try:
        conn = get_connection()
        if not conn:
            QtWidgets.QMessageBox.critical(cadprod, "Erro", "Sem conexão com banco de dados.")
            return

        codigo = cadprod.lineEdit.text().strip()
        descricao = cadprod.lineEdit_2.text().strip()
        preco = cadprod.lineEdit_3.text().strip()

        if cadprod.radioButton.isChecked():
            categoria = "Informática"
        elif cadprod.radioButton_2.isChecked():
            categoria = "Impressora"
        else:
            categoria = "Eletrônicos"

        if not (codigo and descricao and preco):
            QtWidgets.QMessageBox.warning(cadprod, "Aviso", "Preencha todos os campos.")
            conn.close()
            return

        try:
            preco = float(preco)
        except Exception:
            QtWidgets.QMessageBox.warning(cadprod, "Aviso", "Preço inválido.")
            conn.close()
            return

        cursor = conn.cursor()
        sql = """
            INSERT INTO produtos (codigo, descricao, preco, categoria)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (codigo, descricao, preco, categoria))
        conn.commit()
        cursor.close()
        conn.close()

        cadprod.lineEdit.clear()
        cadprod.lineEdit_2.clear()
        cadprod.lineEdit_3.clear()
        cadprod.lineEdit.setFocus()

        QtWidgets.QMessageBox.information(cadprod, "Sucesso", "Produto cadastrado!")
    except Exception as e:
        print(f"[ERRO funcao_cadastrar] {str(e)}")
        import traceback
        traceback.print_exc()
        QtWidgets.QMessageBox.critical(cadprod, "Erro", f"Erro: {str(e)}") 


def abrir_tela_listar():
    """Listar produtos na tabela da tela 'listar_dados.ui'"""
    try:
        conn = get_connection()
        if not conn:
            QtWidgets.QMessageBox.critical(cadprod, "Erro", "Sem conexão com banco.")
            return

        telaListar.show()

        cursor = conn.cursor()
        cursor.execute("SELECT id, codigo, descricao, preco, categoria FROM produtos ORDER BY id DESC")
        dados = cursor.fetchall()
        print(dados)
        cursor.close()
        conn.close()

        telaListar.tableWidget.clear()
        telaListar.tableWidget.setRowCount(len(dados))
        telaListar.tableWidget.setColumnCount(5)
        telaListar.tableWidget.setHorizontalHeaderLabels(["ID", "CÓDIGO", "DESCRIÇÃO", "PREÇO", "CATEGORIA"])
        telaListar.tableWidget.horizontalHeader().setStretchLastSection(True)

        for i, row in enumerate(dados):
            for j, valor in enumerate(row):
                telaListar.tableWidget.setItem(i, j, QtWidgets.QTableWidgetItem(str(valor)))

    except Exception as e:
        print(f"[ERRO abrir_tela_listar] {str(e)}")
        import traceback
        traceback.print_exc()
        QtWidgets.QMessageBox.critical(cadprod, "Erro", f"Erro: {str(e)}")

def gerar_pdf():
    """Gerar PDF com todos os produtos (arquivo 'cadastro_produtos.pdf' na pasta atual)"""
    try:
        conn = get_connection()
        if not conn:
            QtWidgets.QMessageBox.critical(telaListar, "Erro", "Sem conexão com banco.")
            return

        cursor = conn.cursor()
        cursor.execute("SELECT id, codigo, descricao, preco, categoria FROM produtos ORDER BY id")
        dados = cursor.fetchall()
        cursor.close()
        conn.close()

        if not dados:
            QtWidgets.QMessageBox.information(telaListar, "Aviso", "Nenhum dado para PDF.")
            return

        pdf_path = os.path.join(os.getcwd(), "cadastro_produtos.pdf")
        pdf = canvas.Canvas(pdf_path)
        pdf.setFont("Times-Bold", 24)
        pdf.drawString(180, 800, "Produtos cadastrados")
        pdf.setFont("Times-Bold", 12)
        pdf.drawString(20, 750, "ID")
        pdf.drawString(80, 750, "CÓDIGO")
        pdf.drawString(180, 750, "DESCRIÇÃO")
        pdf.drawString(380, 750, "PREÇO")
        pdf.drawString(450, 750, "CATEGORIA")

        y = 0
        for row in dados:
            y += 20
            base_y = 750 - y
            pdf.drawString(20, base_y, str(row[0]))
            pdf.drawString(80, base_y, str(row[1]))
            pdf.drawString(180, base_y, str(row[2])[:40])  # corta para não ultrapassar margem
            pdf.drawString(380, base_y, str(row[3]))
            pdf.drawString(450, base_y, str(row[4]))
            if base_y < 50:
                pdf.showPage()
                pdf.setFont("Times-Bold", 12)
                y = 0

        pdf.save()
        QtWidgets.QMessageBox.information(telaListar, "Sucesso", f"PDF gerado em:\n{pdf_path}")

    except Exception as e:
        print(f"[ERRO gerar_pdf] {str(e)}")
        import traceback
        traceback.print_exc()
        QtWidgets.QMessageBox.critical(telaListar, "Erro", f"Erro: {str(e)}")

def excluir_dados():
    """Exclui o registro selecionado na tabela de listagem."""
    linha = telaListar.tableWidget.currentRow()
    if linha < 0:
        QtWidgets.QMessageBox.warning(telaListar, "Atenção", "Selecione uma linha para excluir.")
        return

    id_item = telaListar.tableWidget.item(linha, 0)
    if id_item is None:
        QtWidgets.QMessageBox.warning(telaListar, "Atenção", "Linha inválida.")
        return

    valor_id = id_item.text()

    # Confirmação
    resp = QtWidgets.QMessageBox.question(
        telaListar,
        "Confirmar exclusão",
        f"Deseja excluir o registro ID {valor_id}?",
        QtWidgets.QMessageBox.Yes | QtWidgets.QMessageBox.No
    )
    if resp != QtWidgets.QMessageBox.Yes:
        return

    conn = get_connection()
    if not conn:
        QtWidgets.QMessageBox.critical(telaListar, "Erro", "Sem conexão com banco.")
        return

    try:
        cursor = conn.cursor()
        cursor.execute("DELETE FROM produtos WHERE id = %s", (valor_id,))
        conn.commit()
        cursor.close()
        conn.close()

        # Remover da tabela visual imediatamente
        telaListar.tableWidget.removeRow(linha)
        QtWidgets.QMessageBox.information(telaListar, "Sucesso", f"Registro {valor_id} excluído.")
    except Exception as e:
        print(f"[ERRO excluir_dados] {e}")
        QtWidgets.QMessageBox.critical(telaListar, "Erro", f"Falha ao excluir: {e}")


def editar_dados():
    """Abre a tela de edição preenchida com o registro selecionado."""
    global numero_id

    linha = telaListar.tableWidget.currentRow()
    if linha < 0:
        QtWidgets.QMessageBox.warning(telaListar, "Atenção", "Selecione uma linha para editar.")
        return

    id_item = telaListar.tableWidget.item(linha, 0)
    if id_item is None:
        QtWidgets.QMessageBox.warning(telaListar, "Atenção", "Linha inválida.")
        return

    valor_id = id_item.text()

    conn = get_connection()
    if not conn:
        QtWidgets.QMessageBox.critical(telaListar, "Erro", "Sem conexão com banco.")
        return

    try:
        cursor = conn.cursor()
        cursor.execute(
            "SELECT id, codigo, descricao, preco, categoria FROM produtos WHERE id = %s",
            (valor_id,)
        )
        produto = cursor.fetchone()
        print(f"Produto para edição: {produto}")
        cursor.close()
        conn.close()

        if not produto:
            QtWidgets.QMessageBox.warning(telaListar, "Aviso", "Produto não encontrado.")
            return

        # Preenche a UI de edição
        tela_editar.lineEdit.setText(str(produto[0]))   # id
        tela_editar.lineEdit_2.setText(str(produto[1])) # codigo
        tela_editar.lineEdit_3.setText(str(produto[2])) # descricao
        tela_editar.lineEdit_4.setText(str(produto[3])) # preco
        tela_editar.lineEdit_5.setText(str(produto[4])) # categoria

        numero_id = produto[0]
        tela_editar.show()

    except Exception as e:
        print(f"[ERRO editar_dados] {e}")
        QtWidgets.QMessageBox.critical(telaListar, "Erro", f"Falha ao carregar registro: {e}")


def salvar_valor_editado():
    """Salva as alterações do registro atualmente aberto em 'menu_editar.ui'."""
    global numero_id

    if numero_id is None:
        QtWidgets.QMessageBox.warning(tela_editar, "Atenção", "Nenhum registro selecionado.")
        return

    # Lê os campos editáveis
    codigo = tela_editar.lineEdit_2.text().strip()
    descricao = tela_editar.lineEdit_3.text().strip()
    preco = tela_editar.lineEdit_4.text().strip()
    categoria = tela_editar.lineEdit_5.text().strip()

    if not (codigo and descricao and preco and categoria):
        QtWidgets.QMessageBox.warning(tela_editar, "Atenção", "Preencha todos os campos.")
        return

    # Validação mínima do preço
    try:
        float(preco)
    except Exception:
        QtWidgets.QMessageBox.warning(tela_editar, "Atenção", "O campo Preço deve ser numérico.")
        return

    conn = get_connection()
    if not conn:
        QtWidgets.QMessageBox.critical(tela_editar, "Erro", "Sem conexão com banco.")
        return

    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            UPDATE produtos
               SET codigo=%s, descricao=%s, preco=%s, categoria=%s
             WHERE id=%s
            """,
            (codigo, descricao, preco, categoria, numero_id)
        )
        conn.commit()
        cursor.close()
        conn.close()

        QtWidgets.QMessageBox.information(tela_editar, "Sucesso", "Registro atualizado.")

        # Atualiza a listagem para refletir as alterações
        tela_editar.close()
        telaListar.close()
        abrir_tela_listar()

    except Exception as e:
        print(f"[ERRO salvar_valor_editado] {e}")
        QtWidgets.QMessageBox.critical(tela_editar, "Erro", f"Falha ao atualizar: {e}")


if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)

    # Carrega UIs da pasta 'telas'
    cadprod = uic.loadUi(os.path.join("telas", "cadproduto.ui"))
    cadprod.pushButton.clicked.connect(funcao_cadastrar)
    cadprod.pushButton_2.clicked.connect(abrir_tela_listar)
    telaListar = uic.loadUi(os.path.join("telas", "listar_dados.ui"))
    telaListar.pushButton.clicked.connect(gerar_pdf)
    telaListar.botaoExcluir.clicked.connect(excluir_dados)
    telaListar.botaoEditar.clicked.connect(editar_dados)
    tela_editar = uic.loadUi(os.path.join("telas", "menu_editar.ui"))
    # mostra a janela principal
    cadprod.show()
    # inicia o loop de eventos da aplicação
    sys.exit(app.exec())