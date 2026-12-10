import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from gestionnaire.gestUserSetting import gestUserSetting


class TestGestUserSetting(unittest.TestCase):
    def setUp(self):
        self.tmp_home = tempfile.TemporaryDirectory()
        self.mock_gest = MagicMock()
        self.mock_gest.getOSObjet.return_value.osLinux.return_value = False
        self.mock_gest.getOSObjet.return_value.osMac.return_value = True
        self.mock_gest.getOSObjet.return_value.osWindows.return_value = False

        self.patcher = patch("gestionnaire.gestUserSetting.os.path.expanduser", return_value=self.tmp_home.name)
        self.patcher.start()
        self.user = gestUserSetting(self.mock_gest)

    def tearDown(self):
        self.patcher.stop()
        self.tmp_home.cleanup()

    def test_first_run_and_paths(self):
        self.assertTrue(self.user.getFirstRun())
        self.assertTrue(os.path.isfile(self.user.getTaskPath()))
        self.assertTrue(os.path.isfile(self.user.getEventPath()))
        self.assertTrue(os.path.isfile(self.user.getHistoriquePath()))
        self.assertTrue(os.path.isfile(self.user.getVoicePath()))

    def test_user_identity_and_genre(self):
        self.assertFalse(self.user.setFirstnameUser(""))
        self.assertTrue(self.user.setFirstnameUser("Baptiste"))
        self.assertEqual(self.user.getFirstnameUser(), "Baptiste")

        self.assertFalse(self.user.setLastnameUser(""))
        self.assertTrue(self.user.setLastnameUser("Pauchet"))
        self.assertEqual(self.user.getLastnameUser(), "Pauchet")

        self.assertFalse(self.user.setGenre(""))
        self.assertTrue(self.user.setGenre("monsieur"))
        self.assertEqual(self.user.getGenre(), "monsieur")

    def test_addresses(self):
        self.assertTrue(self.user.set_home_adresse("10 rue A", "75001", "Paris"))
        self.assertEqual(self.user.get_adresse_home(), "10 rue A Paris")
        self.assertEqual(self.user.get_postal_home(), "75001")
        self.assertEqual(self.user.get_town_home(), "Paris")
        self.assertEqual(self.user.get_full_adress_home(), "10 rue A 75001 Paris")

        self.assertTrue(self.user.set_work_adresse("20 rue B", "69001", "Lyon"))
        self.assertEqual(self.user.get_adresse_work(), "20 rue B Lyon")
        self.assertEqual(self.user.get_postal_work(), "69001")
        self.assertEqual(self.user.get_town_work(), "Lyon")
        self.assertEqual(self.user.get_full_adress_work(), "20 rue B 69001 Lyon")

    def test_soft_site_search_github_folders(self):
        self.assertTrue(self.user.setSoft("firefox", "/Applications/Firefox.app"))
        self.assertEqual(self.user.getSoft()["firefox"], "/Applications/Firefox.app")
        self.assertTrue(self.user.removeSoft("firefox"))

        self.assertTrue(self.user.setSite("arrera", "https://arrera-software.fr"))
        self.assertEqual(self.user.getSite()["arrera"], "https://arrera-software.fr")
        self.assertTrue(self.user.removeSite("arrera"))

        self.assertTrue(self.user.setMoteurRecherche("duckduckgo"))
        self.assertEqual(self.user.getMoteurRecherche(), "duckduckgo")

        self.assertTrue(self.user.setTokenGithub("ghp_test"))
        self.assertEqual(self.user.getTokenGithub(), "ghp_test")
        self.assertTrue(self.user.delTokenGithub())

        self.assertTrue(self.user.setWorkFolder("/tmp/work"))
        self.assertEqual(self.user.getWorkFolder(), "/tmp/work")
        self.assertTrue(self.user.removeWorkFolder())

        self.assertTrue(self.user.setVideoDownloadFolder("/tmp/dl"))
        self.assertEqual(self.user.getVideoDownloadFolder(), "/tmp/dl")
        self.assertTrue(self.user.removeVideoDownloadFolder())

    def test_micro_words_hist_ia_voice(self):
        self.assertTrue(self.user.setSoundMicro(True))
        self.assertTrue(self.user.getSoundMicro())
        self.assertTrue(self.user.setSoundMicro(False))
        self.assertEqual(self.user.getSoundMicro(), "0")

        self.assertTrue(self.user.addWord("Opale"))
        self.assertIn("Opale", self.user.getListWord())
        self.assertTrue(self.user.removeWord("Opale"))

        self.assertTrue(self.user.setHist(False))
        self.assertEqual(self.user.getHist(), 0)
        self.assertTrue(self.user.setHist(True))
        self.assertEqual(self.user.getHist(), 1)

        self.assertTrue(self.user.set_ia_model("leger-gemma"))
        self.assertEqual(self.user.get_ia_model(), "leger-gemma")
        self.assertIsNone(self.user.get_use_ia())

        self.mock_gest.getArrVoice.return_value.get_list_voice_model.return_value = ["tom", "siwis", "google"]
        self.assertTrue(self.user.set_voice("tom"))
        self.assertEqual(self.user.get_voice_selected(), "tom")


if __name__ == "__main__":
    unittest.main()
