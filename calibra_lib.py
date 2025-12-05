class calibraLib:
    def __init__(self, arquivo, padrao):
        """
            Inicializa a classe com o nome do arquivo onde a calibração será armazenada.

            Args:
                arquivo (str): Nome do arquivo para armazenar o valor calibrado.
                padrao (float): Valor padrão a ser usado se o arquivo não existir ou estiver vazio.
        """

        self.arquivo = arquivo
        self.padrao = padrao
        self.valoresTemporarios = []
        
        # Cria o arquivo, se não existir, seguindo a calibragem padrão. Caso esteja vazio, preenche com o valor padrão.
        try:
            if open(self.arquivo, "r").read() == "":
                open(self.arquivo, "w").write("320")
        except:
            open(self.arquivo, "w").write("320")

    def escreveTemp(self, angulo):
        """Escreve um valor temporário para cálculo da média."""
        self.valoresTemporarios.append(angulo)

    def mediaGuarda(self):
        """Calcula a média dos valores temporários e grava no arquivo. Se não houver valores temporários, grava o valor padrão."""
        # Se não houver valores temporários, usa o valor padrão
        if len(self.valoresTemporarios) == 0:
            self.media = self.padrao

        # Calcula a média dos valores temporários e salva no arquivo
        else:
            self.media = sum(self.valoresTemporarios)/len(self.valoresTemporarios)
            open(self.arquivo, "w").write(str(self.media))
            return self.media

    def valor(self):
        """Lê o valor calibrado do arquivo."""
        return float(open(self.arquivo, "r").read())
    
    def reset(self):
        """Redefine o valor de calibração para o padrão."""
        open(self.arquivo, "w").write("320")

    def resetaTemp(self):
        """Reseta a lista de valores temporários."""
        self.valoresTemporarios = []

    def tempCount(self):
        """Retorna a contagem de valores temporários armazenados."""
        return len(self.valoresTemporarios)
    

# Teste da biblioteca
if __name__ == "__main__":
    calibra = calibraLib("calibra.txt", 320)
    calibra.escreveTemp(300)
    calibra.escreveTemp(360)
    print(str(calibra.tempCount()))
    calibra.mediaGuarda()