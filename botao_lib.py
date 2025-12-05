"""
Biblioteca para detecção de diferentes padrões de pressionar um botão em MicroPython
Versão corrigida com máquina de estados
"""

import machine
import time

# Configuração do botão principal - porta 22
botao = machine.Pin(22, machine.Pin.IN, machine.Pin.PULL_UP)

# Estados do botão
ESTADO_LIBERADO = 0
ESTADO_PRESSIONADO = 1
ESTADO_AGUARDANDO_SEGUNDO = 2
ESTADO_PULSO_LONGO = 3

# Configurações de tempo
TEMPO_DEBOUNCE = 50       # ms
TEMPO_PULSO_LONGO = 800   # ms
TEMPO_DUPLO_CLIQUE = 400  # ms

class DetectorBotao:
    def __init__(self):
        self.estado = ESTADO_LIBERADO
        self.tempo_inicio = 0
        self.ultimo_evento = 0
        self.evento_pendente = None
        self.contador_cliques = 0
        
    def ler_botao_fisico(self):
        """Lê o estado físico do botão com debounce"""
        return botao.value() == 0  # Invertido por causa do PULL_UP
        
    def processar(self):
        """Processa o estado do botão e retorna evento detectado"""
        tempo_atual = time.ticks_ms()
        botao_pressionado = self.ler_botao_fisico()
        
        if self.estado == ESTADO_LIBERADO:
            if botao_pressionado:
                # Botão foi pressionado
                self.tempo_inicio = tempo_atual
                self.estado = ESTADO_PRESSIONADO
                
        elif self.estado == ESTADO_PRESSIONADO:
            if not botao_pressionado:
                # Botão foi solto
                duracao = time.ticks_diff(tempo_atual, self.tempo_inicio)
                
                if duracao >= TEMPO_PULSO_LONGO:
                    # Foi um pulso longo
                    self.estado = ESTADO_LIBERADO
                    self.ultimo_evento = tempo_atual
                    return "PULSO_LONGO"
                else:
                    # Foi um pulso curto, pode ser início de duplo clique
                    self.contador_cliques = 1
                    self.tempo_inicio = tempo_atual
                    self.estado = ESTADO_AGUARDANDO_SEGUNDO
                    
            elif time.ticks_diff(tempo_atual, self.tempo_inicio) >= TEMPO_PULSO_LONGO:
                # Ainda pressionado e passou do tempo limite
                self.estado = ESTADO_PULSO_LONGO
                
        elif self.estado == ESTADO_PULSO_LONGO:
            if not botao_pressionado:
                # Solta após pulso longo
                self.estado = ESTADO_LIBERADO
                self.ultimo_evento = tempo_atual
                return "PULSO_LONGO"
                
        elif self.estado == ESTADO_AGUARDANDO_SEGUNDO:
            if botao_pressionado:
                # Segundo clique iniciado
                self.tempo_inicio = tempo_atual
                self.estado = ESTADO_PRESSIONADO
                self.contador_cliques = 2
                
            elif time.ticks_diff(tempo_atual, self.tempo_inicio) >= TEMPO_DUPLO_CLIQUE:
                # Timeout para segundo clique - foi clique simples
                self.estado = ESTADO_LIBERADO
                self.ultimo_evento = tempo_atual
                return "CLIQUE_SIMPLES"
        
        # Verifica se completou duplo clique
        if self.contador_cliques == 2 and self.estado == ESTADO_LIBERADO:
            self.contador_cliques = 0
            self.ultimo_evento = tempo_atual
            return "DUPLO_CLIQUE"
            
        return None

# Instância global do detector
_detector = DetectorBotao()

def configurar_botao(pino):
    """Configura o pino do botão"""
    global botao
    botao = machine.Pin(pino, machine.Pin.IN, machine.Pin.PULL_UP)

def detectar_um_pulso():
    """Detecta um clique simples"""
    evento = _detector.processar()
    return evento == "CLIQUE_SIMPLES"

def detectar_dois_pulsos():
    """Detecta duplo clique"""
    evento = _detector.processar()
    return evento == "DUPLO_CLIQUE"

def detectar_pulso_longo():
    """Detecta pulso longo"""
    evento = _detector.processar()
    return evento == "PULSO_LONGO"

def obter_evento():
    """Retorna o próximo evento de botão ou None"""
    return _detector.processar()

# Função de teste
def demonstracao():
    """Demonstra o funcionamento da biblioteca"""
    print("=== TESTE DO BOTÃO ===")
    print("Clique simples, duplo clique, ou mantenha pressionado")
    print("Ctrl+C para sair\n")
    
    try:
        while True:
            evento = obter_evento()
            if evento:
                if evento == "CLIQUE_SIMPLES":
                    print(">>> CLIQUE SIMPLES detectado!")
                elif evento == "DUPLO_CLIQUE":
                    print(">>> DUPLO CLIQUE detectado!")
                elif evento == "PULSO_LONGO":
                    print(">>> PULSO LONGO detectado!")
                    
            time.sleep_ms(10)
            
    except KeyboardInterrupt:
        print("\nTeste encerrado.")

if __name__ == "__main__":
    demonstracao()