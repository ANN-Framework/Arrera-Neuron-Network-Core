import json
import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from librairy.ArreraIALoad import ArreraIALoad
from librairy.PArreraServer import PArreraServer
from librairy.arrera_voice import CArreraVoice
from librairy.model_downloader import model_downloader
from librairy.parreraclient import PArreraClient


class TestModelDownloader(unittest.TestCase):
    def test_catalog_and_hardware_recommendation(self):
        with tempfile.TemporaryDirectory() as tmp_home, patch(
            "librairy.model_downloader.os.path.expanduser", return_value=tmp_home
        ):
            md = model_downloader(ia_os_directory=False)
            models = md.get_model_list()
            self.assertIn("leger-gemma", models)
            self.assertIn("moyen-qwen", models)

            all_dict = md.get_all_models_dict()
            self.assertIn("leger-gemma", all_dict)

            name, url, desc = md.get_data_model("leger-gemma")
            self.assertIn("Gemma", name)
            self.assertTrue(url.startswith("https://"))
            self.assertTrue(len(desc) > 0)

            self.assertIsNone(md.get_model_on_dir())
            self.assertEqual(md.get_model_download(), [])
            self.assertIsNone(md.get_path_model("leger-gemma"))

            rec = md.get_hardware_recommendation()
            self.assertIn("recommended_model", rec)
            self.assertIn("compatible_models", rec)
            self.assertEqual(md.get_recommended_model(), rec["recommended_model"])


class TestArreraIALoad(unittest.TestCase):
    def test_system_instructions_and_load_unload(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            model_file = os.path.join(tmp_dir, "fake.gguf")
            with open(model_file, "wb") as f:
                f.write(b"GGUF")

            help_file = os.path.join(tmp_dir, "help.txt")
            with open(help_file, "w", encoding="utf-8") as f:
                f.write("System instruction from file")

            with patch("librairy.ArreraIALoad.Llama") as mock_llama:
                mock_instance = mock_llama.return_value
                mock_instance.create_chat_completion.return_value = {
                    "choices": [{"message": {"content": '{"action": "ok"}'}}]
                }

                ia = ArreraIALoad()
                self.assertFalse(ia.is_model_loaded())
                self.assertFalse(ia.add_system_instruction("   "))
                self.assertTrue(ia.add_system_instruction("You are Opale"))
                self.assertTrue(ia.load_help_file(help_file))
                self.assertFalse(ia.load_help_file(os.path.join(tmp_dir, "missing.txt")))

                self.assertTrue(ia.load_model_gguf(model_file))
                self.assertTrue(ia.is_model_loaded())
                self.assertEqual(ia.get_current_ctx(), ia.DEFAULT_CTX)
                self.assertTrue(ia.ensure_ctx(ia.DEFAULT_CTX))

                res = ia.send_request("Bonjour")
                self.assertEqual(res, '{"action": "ok"}')

                ia.unload_help()
                ia.unload_model()
                self.assertFalse(ia.is_model_loaded())

    def test_load_missing_model_raises(self):
        ia = ArreraIALoad()
        with self.assertRaises(ValueError):
            ia.load_model_gguf("/nonexistent/model.gguf")


class TestPArreraClientAndServer(unittest.TestCase):
    @patch("librairy.parreraclient.create_connection")
    def test_client_lifecycle(self, mock_create):
        ws = MagicMock()
        mock_create.return_value = ws
        ws.recv.return_value = "hello"

        client = PArreraClient("Opale")
        self.assertFalse(client.connectToServeur(""))
        self.assertTrue(client.connectToServeur("ws://localhost:9000"))
        ws.send.assert_called_with("namesoft Opale")

        self.assertTrue(client.sendMessage("ping"))
        self.assertEqual(client.receiveMessage(), "hello")
        self.assertTrue(client.disconnect())

    def test_server_message_queue_and_flags(self):
        srv = PArreraServer()
        self.assertFalse(srv.a_des_messages())
        self.assertIsNone(srv.recuperer_message())
        self.assertFalse(srv.verifier_et_baisser_drapeau())
        self.assertIsNone(srv.lire_dernier_client())

        srv.messages_recus.append({"client": "test", "message": "hi"})
        self.assertTrue(srv.a_des_messages())
        self.assertEqual(srv.recuperer_message(), {"client": "test", "message": "hi"})
        self.assertFalse(srv.a_des_messages())


class TestCArreraVoice(unittest.TestCase):
    def test_voice_init_and_getters(self):
        with tempfile.TemporaryDirectory() as tmp_home:
            voice_json = os.path.join(tmp_home, "voice.json")
            with open(voice_json, "w", encoding="utf-8") as f:
                json.dump({"voice": "google"}, f)

            mock_gest = MagicMock()
            mock_gest.getOSObjet.return_value.osLinux.return_value = False
            mock_gest.getOSObjet.return_value.osMac.return_value = True
            mock_gest.getOSObjet.return_value.osWindows.return_value = False
            mock_gest.getUserConf.return_value.getVoicePath.return_value = voice_json
            mock_gest.getUserConf.return_value.getVoiceModel.return_value = "google"
            mock_gest.getUserConf.return_value.getSoundMicro.return_value = False
            mock_gest.getUserConf.return_value.getListWord.return_value = ["opale"]
            mock_gest.getNetworkObjet.return_value.getEtatInternet.return_value = False

            with patch("librairy.arrera_voice.os.path.expanduser", return_value=tmp_home):
                voice = CArreraVoice(mock_gest)
                self.assertEqual(voice.get_list_voice_model(), ["tom", "siwis", "google"])
                self.assertEqual(voice.getTextMicro(), "")
                self.assertEqual(voice.getNbWord(), 1)
                self.assertEqual(voice.get_trigger_status(), 0)
                voice.stop_listen()

                with patch("librairy.arrera_voice.sd.stop") as mock_sd_stop:
                    voice.stop_say()
                    mock_sd_stop.assert_called_once()
                    self.assertTrue(voice._CArreraVoice__stop_say_flag)


if __name__ == "__main__":
    unittest.main()
