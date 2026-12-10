from fnc.fncBase import fncBase,gestionnaire
import threading as th

class fncLecture(fncBase) :
    def __init__(self,gestionnaire:gestionnaire):
        super().__init__(gestionnaire)
        self.__arrVoice = self._gestionnaire.getArrVoice()
        self.__thRead = None
        
    def __readText(self, texte:str):
        self.__thRead = th.Thread(target=self.__arrVoice.say, args=(texte,))
        self.__thRead.start()

    def read(self, texte: str):
        if self.getStatTheard():
            self.stop()
        self.__readText(texte)

    def stop(self):
        if self.getStatTheard():
            self.__arrVoice.stop_say()
            return True
        return False

    def getStatTheard(self):
        if self.__thRead is not None :
            return self.__thRead.is_alive()
        else :
            return False