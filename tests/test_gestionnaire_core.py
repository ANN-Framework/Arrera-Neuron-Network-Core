import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from config.confNeuron import confNeuron
from gestionnaire.HeadlessGuiManager import HeadlessGuiManager
from gestionnaire.gestHistorique import gestHistorique
from gestionnaire.gestKeyword import gestKeyword
from gestionnaire.gestLangue import gestLangue
from gestionnaire.gestMemoire import gestMemoire
from gestionnaire.gestSTR import gestSTR
from gestionnaire.gestSession import gestSession
from gestionnaire.gestSocket import gestSocket


class TestGestSTR(unittest.TestCase):
    def test_netoyage(self):
        s = gestSTR()
        self.assertEqual(s.netoyage('Bonjour-L_Été "à" çêôùûîâëïüö'), 'bonjour l éte  a  ceouuiaeiuo')

    def test_firstMots(self):
        self.assertEqual(gestSTR.firstMots("je veux ouvrir firefox", ["firefox", "ouvrir"]), "ouvrir")
        self.assertEqual(gestSTR.firstMots("bonjour", ["test"]), "")


class TestGestSession(unittest.TestCase):
    def test_session_turns_and_context(self):
        session = gestSession(MagicMock(), max_turns=2)
        self.assertTrue(session.isEmpty())
        self.assertEqual(session.getMaxTurns(), 2)
        self.assertFalse(session.addTurn("", ""))

        self.assertTrue(session.addTurn("Salut", "Bonjour !"))
        self.assertTrue(session.addTurn("Heure ?", "14h00"))
        self.assertTrue(session.addTurn("Météo ?", "Soleil"))

        # Max turns = 2, first turn dropped
        hist = session.getHistory()
        self.assertEqual(len(hist), 2)
        self.assertEqual(session.getLastUserQuery(), "Météo ?")
        self.assertEqual(session.getLastAssistantResponse(), "Soleil")

        ctx = session.getPromptContext()
        self.assertIn("Utilisateur : Météo ?", ctx)
        self.assertIn("Assistant : Soleil", ctx)

        self.assertFalse(session.setMaxTurns(0))
        self.assertTrue(session.setMaxTurns(4))
        self.assertEqual(session.getMaxTurns(), 4)

        self.assertTrue(session.clearSession())
        self.assertTrue(session.isEmpty())
        self.assertEqual(session.getPromptContext(), "")


class TestGestMemoire(unittest.TestCase):
    def test_memory_crud_and_context(self):
        with tempfile.TemporaryDirectory() as tmp_home:
            mock_gest = MagicMock()
            mock_gest.getOSObjet.return_value.osLinux.return_value = False
            mock_gest.getOSObjet.return_value.osMac.return_value = True
            mock_gest.getOSObjet.return_value.osWindows.return_value = False

            with patch("gestionnaire.gestMemoire.os.path.expanduser", return_value=tmp_home):
                mem = gestMemoire(mock_gest)
                self.assertIn("aucun souvenir", mem.listMemories())
                self.assertEqual(mem.getPromptContext(), "")

                self.assertFalse(mem.addMemory("   "))
                self.assertTrue(mem.addMemory("que J'aime le café"))
                # Duplicate check (accent/case insensitive)
                self.assertTrue(mem.addMemory("j aime le cafe"))
                self.assertEqual(len(mem.loadMemories()), 1)

                self.assertTrue(mem.addMemory("J'habite à Lyon"))
                self.assertIn("1. J'aime le café", mem.listMemories())
                self.assertIn("MÉMOIRE PERSISTANTE", mem.getPromptContext())

                # Delete by index
                self.assertFalse(mem.deleteMemory("99"))
                self.assertTrue(mem.deleteMemory("le souvenir 1"))
                self.assertEqual(len(mem.loadMemories()), 1)

                # Delete by keyword
                self.assertTrue(mem.deleteMemory("Lyon"))
                self.assertEqual(len(mem.loadMemories()), 0)

                self.assertTrue(mem.addMemory("Test clear"))
                self.assertTrue(mem.clearMemories())
                self.assertEqual(mem.loadMemories(), [])


class TestGestHistorique(unittest.TestCase):
    def test_add_save_and_load_hist(self):
        with tempfile.TemporaryDirectory() as tmp_home:
            mock_gest = MagicMock()
            mock_gest.getOSObjet.return_value.osLinux.return_value = False
            mock_gest.getOSObjet.return_value.osMac.return_value = True
            mock_gest.getOSObjet.return_value.osWindows.return_value = False

            with patch("gestionnaire.gestHistorique.os.path.expanduser", return_value=tmp_home):
                hist = gestHistorique(mock_gest)
                self.assertFalse(hist.add_action("invalid_type", "foo"))
                self.assertFalse(hist.add_action("open_soft", ""))
                self.assertTrue(hist.add_action("open_soft", "safari"))
                self.assertTrue(hist.saveHist())
                self.assertTrue(hist.loadHist())
                mock_gest.getGestFNC.return_value.getFNCOpen.return_value.openSoft.assert_called_with("safari")


class TestGestKeyword(unittest.TestCase):
    def test_keyword_loading_and_matching(self):
        kw = gestKeyword("keyword/")
        words = kw.getListKeyword("interface", "parametre")
        self.assertIsInstance(words, list)
        self.assertEqual(kw.getListKeyword("other", "parametre"), [])
        self.assertFalse(kw.checkInterface("bonjour tout le monde", "nonexistent_func"))


class TestGestLangue(unittest.TestCase):
    def test_langue_phrases_and_personnalite(self):
        mock_gest = MagicMock()
        mock_user = mock_gest.getUserConf.return_value
        mock_user.getFirstnameUser.return_value = "Baptiste"
        mock_user.getLastnameUser.return_value = "Pauchet"
        mock_user.getGenre.return_value = "monsieur"

        lang = gestLangue("language/vouvoiment/", mock_gest, ["Opale", "Aider", "Baptiste"], ["meteo"])
        self.assertEqual(lang.getDataUser(), ["Baptiste", "Pauchet", "monsieur"])
        self.assertTrue(len(lang.nocomprehension()) > 0)
        self.assertTrue(len(lang.bootNoHist()) > 0)
        self.assertTrue(len(lang.bootWithHist()) > 0)
        self.assertTrue(len(lang.aurevoir(10)) > 0)
        self.assertIn("Rôle :", lang.getPersonnalite())


class TestHeadlessGuiManager(unittest.TestCase):
    def test_headless_defaults(self):
        gui = HeadlessGuiManager()
        self.assertFalse(gui.is_gui_available())
        self.assertEqual(gui.get_prompt(), "")
        self.assertEqual(gui.textOut(), "")
        self.assertFalse(gui.setGUIActive("agenda"))
        self.assertFalse(gui.launch_gui())
        self.assertFalse(gui.activeAgenda())
        self.assertFalse(gui.activeTache())
        self.assertFalse(gui.activeHelp("test"))
        self.assertFalse(gui.active_morning_brief())
        self.assertFalse(gui.active_afternoon_brief())
        self.assertFalse(gui.active_evening_brief())
        self.assertFalse(gui.active_actu_all())
        self.assertFalse(gui.active_actu_main())
        self.assertFalse(gui.active_actu_tech())
        self.assertFalse(gui.active_actu_culture())
        self.assertFalse(gui.active_actu_sport())
        self.assertFalse(gui.active_actu_science())
        self.assertFalse(gui.activeMail())


class TestGestSocket(unittest.TestCase):
    @patch("gestionnaire.gestSocket.PArreraClient")
    @patch("gestionnaire.gestSocket.PArreraServer")
    def test_socket_server_and_client_methods(self, mock_srv_cls, mock_cli_cls):
        mock_srv = mock_srv_cls.return_value
        mock_srv.a_des_messages.return_value = True
        mock_srv.recuperer_message.return_value = {"client": "c1", "message": "hi"}
        mock_srv.clients = {"c1": object()}
        mock_srv.verifier_et_baisser_drapeau.return_value = True
        mock_srv.lire_dernier_client.return_value = "c1"

        mock_cli = mock_cli_cls.return_value
        mock_cli.connectToServeur.return_value = True
        mock_cli.sendMessage.return_value = True

        gs = gestSocket("Opale")
        self.assertTrue(gs.get_client_is_on())
        self.assertTrue(gs.send_data_with_clien("hello"))
        self.assertTrue(gs.get_server_is_on())
        self.assertTrue(gs.get_message_is_received_from_server())
        self.assertEqual(gs.get_message_from_server(), {"client": "c1", "message": "hi"})
        self.assertTrue(gs.send_data_with_server_to("c1", "yo"))
        self.assertTrue(gs.broadcast_data_with_server("all"))
        self.assertTrue(gs.is_client_connected_to_server("c1"))
        self.assertEqual(gs.get_server_clients_list(), ["c1"])
        self.assertTrue(gs.get_new_client_is_connected())
        self.assertEqual(gs.get_name_new_client(), "c1")

        gs.stop_socket_client()
        self.assertFalse(gs.get_client_is_on())
        gs.stop_socket_server()
        self.assertFalse(gs.get_server_is_on())


if __name__ == "__main__":
    unittest.main()
