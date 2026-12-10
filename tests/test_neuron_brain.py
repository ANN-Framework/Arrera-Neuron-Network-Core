import json
import os
import sys
import unittest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from brain.brain import ABrain
from config.confNeuron import confNeuron
from neuron.CNeuronBase import neuronBase
from neuron.IARouter import IARouter
from neuron.core_neuron import core_neuron
from neuron.interface import interface
from neuron.markdown import neuroneMarkdown


class TestCNeuronBase(unittest.TestCase):
    def test_base_defaults(self):
        mock_gest = MagicMock()
        nb = neuronBase(mock_gest)
        self.assertEqual(nb.getListSortie(), ["", ""])
        self.assertEqual(nb.getValeurSortie(), 0)
        self.assertIsNone(nb.neurone("test"))


class TestInterfaceAndMarkdownNeurons(unittest.TestCase):
    def test_interface_neuron_triggers_gui(self):
        mock_gest = MagicMock()
        mock_kw = mock_gest.getKeywordObjet.return_value
        mock_kw.checkInterface.side_effect = lambda req, fn: fn == "opensoft"
        mock_gest.getGestIA.return_value.generate_final_response.return_value = "Ouverture..."

        ni = interface(mock_gest)
        self.assertTrue(ni.neurone("ouvre firefox"))
        self.assertEqual(ni.getValeurSortie(), 1)

    def test_markdown_neuron_no_socket_client(self):
        mock_gest = MagicMock()
        mock_gest.getSocketObjet.return_value.get_server_clients_list.return_value = []
        nm = neuroneMarkdown(mock_gest)
        self.assertFalse(nm.neurone("ouvre markdown"))


class TestCoreNeuron(unittest.TestCase):
    def test_core_neuron_intents(self):
        mock_gest = MagicMock()
        mock_gest.getGestGUI.return_value.is_gui_available.return_value = False
        mock_gest.getGestFNC.return_value.getFNCMeteo.return_value.weather_current.return_value = True
        mock_gest.getGestFNC.return_value.getFNCMeteo.return_value.getNameTown.return_value = "Paris"
        mock_gest.getGestFNC.return_value.getFNCMeteo.return_value.getTemperature.return_value = 20
        mock_gest.getGestFNC.return_value.getFNCMeteo.return_value.getDescription.return_value = "Soleil"
        mock_gest.getGestIA.return_value.generate_final_response.return_value = "Il fait 20°C à Paris."

        cn = core_neuron(mock_gest)
        cn.neuron("METEO", "quel temps fait-il")
        self.assertEqual(cn.getValeurSortie(), 1)
        self.assertEqual(cn.getListSortie(), ["Il fait 20°C à Paris.", ""])


class TestIARouter(unittest.TestCase):
    def test_route_calculatrice_and_reponse_simple(self):
        mock_gest = MagicMock()
        mock_gest.getConfigFile.return_value = confNeuron(
            name="Opale", lang="fr", bute="Aider", createur="Baptiste",
            etatService=1, etatTime=1, etatApi=1, etatWork=1, etatOpen=1, etatSearch=1, etatCodehelp=1
        )
        mock_gest.getGestFNC.return_value.getFNCCalculatrice.return_value.adition.return_value = 7
        mock_gest.getGestIA.return_value.classify_intent.return_value = json.dumps(
            {"action": "calculatrice", "args": ["addition", "3", "4"]}
        )
        mock_gest.getGestIA.return_value.generate_final_response.return_value = "Le résultat est 7."
        mock_gest.getGestIA.return_value.get_reponse_ia.return_value = "Le résultat est 7."

        router = IARouter(mock_gest)
        self.assertTrue(router.route("combien font 3 + 4"))
        self.assertEqual(router.getValeurSortie(), 1)
        self.assertEqual(router.getListSortie(), ["Le résultat est 7.", ""])

        mock_gest.getGestIA.return_value.classify_intent.return_value = json.dumps(
            {"action": "reponse_simple", "reponse": "Bonjour !", "args": []}
        )
        mock_gest.getGestIA.return_value.get_reponse_ia.return_value = "Bonjour !"
        self.assertTrue(router.route("bonjour"))
        self.assertEqual(router.getListSortie(), ["Bonjour !", ""])


class TestABrain(unittest.TestCase):
    @patch("brain.brain.gestionnaire")
    def test_brain_stop_boot_shutdown_and_neuron(self, mock_gest_cls):
        mock_gest = mock_gest_cls.return_value
        mock_gest.boot.return_value = "Bonjour"
        mock_gest.getLanguageObjet.return_value.aurevoir.return_value = "Au revoir"
        mock_gest.getGestIA.return_value.get_queue_size.return_value = 0
        mock_gest.getGestIA.return_value.is_busy.return_value = False
        mock_gest.getGestIA.return_value.classify_intent.return_value = "COMPLEXE"
        mock_gest.getGestNeuron.return_value.getSocket.return_value = False
        mock_gest.getGestNeuron.return_value.ninterface.neurone.return_value = False
        mock_gest.getGestNeuron.return_value.nmarkdown.neurone.return_value = False
        mock_gest.getGestNeuron.return_value.ncore.getValeurSortie.return_value = 0
        mock_gest.getGestNeuron.return_value.iarouter.route.return_value = True
        mock_gest.getGestNeuron.return_value.iarouter.getListSortie.return_value = ["Réponse IA"]
        mock_gest.getGestNeuron.return_value.iarouter.getValeurSortie.return_value = 1
        mock_gest.netoyageChaine.side_effect = lambda s: s.lower().strip()
        mock_gest.getName.return_value = "opale"

        cfg = confNeuron(name="Opale", lang="fr", bute="Aider", createur="Baptiste")
        brain = ABrain(cfg)

        self.assertEqual(brain.boot(), "Bonjour")
        self.assertEqual(brain.get_ia_queue_size(), 0)
        self.assertFalse(brain.is_ia_busy())
        self.assertIsInstance(brain.updateAssistant(), bool)

        self.assertTrue(brain.is_stop_assistant_requette("au revoir"))
        self.assertFalse(brain.is_stop_assistant_requette("quelle heure est-il"))

        self.assertIsNone(brain.neuron("bonjour"))
        self.assertEqual(brain.getListSortie(), ["Réponse IA"])
        self.assertEqual(brain.getValeurSortie(), 1)
        self.assertEqual(brain.getNeuronUsed(), "IA")

        self.assertEqual(brain.shutdown(), "Au revoir")


if __name__ == "__main__":
    unittest.main()
