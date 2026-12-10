import os
import sys
import unittest
from unittest.mock import MagicMock, patch
import requests

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from config.confNeuron import confNeuron
from config.tiger_demon import tiger_demon


class TestConfNeuron(unittest.TestCase):
    def test_defaults_and_fields(self):
        cfg = confNeuron(
            name="Opale",
            lang="fr",
            bute="Assistant",
            createur="Arrera",
        )
        self.assertEqual(cfg.name, "Opale")
        self.assertEqual(cfg.lang, "fr")
        self.assertEqual(cfg.bute, "Assistant")
        self.assertEqual(cfg.createur, "Arrera")
        self.assertEqual(cfg.listFonction, [])
        self.assertEqual(cfg.moteurderecherche, "")
        self.assertEqual(cfg.etatService, 0)
        self.assertEqual(cfg.brief_enable, 1)
        self.assertFalse(cfg.voiceAssistant)
        self.assertFalse(cfg.ia_os_directory)


class TestTigerDemon(unittest.TestCase):
    @patch("config.tiger_demon.requests.get")
    def test_update_available(self, mock_get):
        ping_resp = MagicMock()
        index_resp = MagicMock()
        index_resp.json.return_value = {
            "application": [{"name": "Opale", "version": "2.0.0"}]
        }
        mock_get.side_effect = [ping_resp, index_resp]

        td = tiger_demon("Opale", "1.0.0")
        self.assertTrue(td.getInternet())
        self.assertEqual(td.get_local_version(), "1.0.0")
        self.assertEqual(td.get_online_version(), "2.0.0")
        self.assertTrue(td.checkUpdate())

    @patch("config.tiger_demon.requests.get")
    def test_no_update_when_same_version_or_dev(self, mock_get):
        ping_resp = MagicMock()
        index_resp = MagicMock()
        index_resp.json.return_value = {
            "assistants": [{"name": "Opale", "version": "1.0.0"}]
        }
        mock_get.side_effect = [ping_resp, index_resp]

        td = tiger_demon("Opale", "1.0.0")
        self.assertFalse(td.checkUpdate())

        mock_get.side_effect = [ping_resp, index_resp]
        td_dev = tiger_demon("Opale", "dev")
        self.assertFalse(td_dev.checkUpdate())

    @patch("config.tiger_demon.requests.get")
    def test_no_internet(self, mock_get):
        mock_get.side_effect = requests.RequestException("offline")
        td = tiger_demon("Opale", "1.0.0")
        self.assertFalse(td.getInternet())
        self.assertFalse(td.load_version())
        self.assertFalse(td.checkUpdate())


if __name__ == "__main__":
    unittest.main()
