import json
import os
import sys
import tempfile
import unittest
from datetime import datetime
from unittest.mock import MagicMock, patch
import requests

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from librairy.arrera_date import CArreraDate
from librairy.audio_data import get_bip_sound_stream, get_micro_sound_stream
from librairy.dectectionOS import OS
from librairy.network import network
from librairy.openSoftware import OpenSoftware
from librairy.resource_lib import resource_lib
from librairy.travailJSON import jsonWork


class TestCArreraDate(unittest.TestCase):
    def test_date_methods(self):
        fixed = datetime(2026, 3, 5, 9, 4, 7)
        with patch("librairy.arrera_date.datetime") as mock_dt:
            mock_dt.now.return_value = fixed
            d = CArreraDate()
            self.assertEqual(d.heure(), "9")
            self.assertEqual(d.minute(), "4")
            self.assertEqual(d.second(), "7")
            self.assertEqual(d.jour(), "05")
            self.assertEqual(d.jourSimple(), "5")
            self.assertEqual(d.nbMois(), "03")
            self.assertEqual(d.nbMoisSimple(), "3")
            self.assertEqual(d.mois(), "Mars")
            self.assertEqual(d.annes(), "2026")
            self.assertEqual(d.getDateToday(), "2026-3-5")
            self.assertEqual(d.dateTowmoro(), "2026-03-04")
            self.assertEqual(d.otherPastDate(2), "2026-3-3")
            self.assertEqual(d.otherAfterDate(3), "2026-3-8")

            later = datetime(2026, 12, 15, 14, 20, 30)
            mock_dt.now.return_value = later
            d.rafraichisement()
            self.assertEqual(d.jour(), "15")
            self.assertEqual(d.nbMois(), "12")
            self.assertEqual(d.mois(), "Décembre")


class TestOS(unittest.TestCase):
    def test_os_detection(self):
        with patch("librairy.dectectionOS.platform.system", return_value="Darwin"):
            o = OS()
            self.assertTrue(o.osMac())
            self.assertFalse(o.osLinux())
            self.assertFalse(o.osWindows())

        with patch("librairy.dectectionOS.platform.system", return_value="Linux"):
            o = OS()
            self.assertTrue(o.osLinux())
            self.assertFalse(o.osMac())

        with patch("librairy.dectectionOS.platform.system", return_value="Windows"):
            o = OS()
            self.assertTrue(o.osWindows())


class TestJsonWork(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.json_path = os.path.join(self.tmp_dir.name, "data.json")
        with open(self.json_path, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "name": "Opale",
                    "nested": {"key": "val"},
                    "items": ["a", "b"],
                    "mapping": {"k1": "v1"},
                },
                f,
            )
        self.jw = jsonWork(self.json_path)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_read_methods(self):
        self.assertEqual(self.jw.getJSONDict()["name"], "Opale")
        self.assertEqual(self.jw.getContentJsonFlag("name"), "Opale")
        self.assertIsNone(self.jw.getContentJsonFlag("missing"))
        self.assertEqual(self.jw.getContentJsonMultiFlag("nested", "key"), "val")
        self.assertEqual(self.jw.getFlagListJson("items"), ["a", "b"])
        self.assertEqual(self.jw.getFlagDictJson("mapping"), {"k1": "v1"})

    def test_write_and_unset_methods(self):
        self.assertTrue(self.jw.setValeurJson("name", "SIX"))
        self.assertEqual(self.jw.getContentJsonFlag("name"), "SIX")

        self.assertTrue(self.jw.setListJson("items", "c"))
        self.assertEqual(self.jw.getFlagListJson("items"), ["a", "b", "c"])
        self.assertTrue(self.jw.unsetListJson("items", "b"))
        self.assertEqual(self.jw.getFlagListJson("items"), ["a", "c"])

        self.assertTrue(self.jw.setDictJson("mapping", "k2", "v2"))
        self.assertEqual(self.jw.getFlagDictJson("mapping"), {"k1": "v1", "k2": "v2"})
        self.assertTrue(self.jw.unsetDictJson("mapping", "k1"))
        self.assertEqual(self.jw.getFlagDictJson("mapping"), {"k2": "v2"})

        self.assertTrue(self.jw.unsetValeurJson("name"))
        self.assertEqual(self.jw.getContentJsonFlag("name"), "")

    def test_set_dict_on_json_and_reorg(self):
        reorg_path = os.path.join(self.tmp_dir.name, "reorg.json")
        jw2 = jsonWork(reorg_path)
        self.assertTrue(
            jw2.setDictOnJson(
                {
                    "0": {"title": "first"},
                    "1": {"title": "second"},
                }
            )
        )
        self.assertTrue(jw2.unsetDictByFlag("title", "first"))
        self.assertEqual(jw2.getJSONDict(), {"0": {"title": "second"}})


class TestResourceLib(unittest.TestCase):
    def test_resource_path_and_tmp_directory(self):
        r = resource_lib()
        path = r.resource_path("config/listFete.json")
        self.assertTrue(os.path.exists(path))
        self.assertEqual(r.resource_path("nonexistent/file.txt"), "nonexistent/file.txt")
        self.assertTrue(r.tmp_directory().endswith(".tmp") or r.tmp_directory().endswith("tmp"))


class TestNetwork(unittest.TestCase):
    @patch("librairy.network.requests.get")
    def test_internet_status(self, mock_get):
        mock_get.return_value = MagicMock()
        n = network()
        self.assertTrue(n.getEtatInternet())

        mock_get.side_effect = requests.ConnectionError("down")
        self.assertFalse(n.getEtatInternet())


class TestOpenSoftware(unittest.TestCase):
    def test_set_location_and_open_mac(self):
        with patch("librairy.openSoftware.OS") as mock_os_cls, patch(
            "librairy.openSoftware.subprocess.Popen"
        ) as mock_popen:
            mock_os = mock_os_cls.return_value
            mock_os.osWindows.return_value = False
            mock_os.osLinux.return_value = False
            mock_os.osMac.return_value = True

            opener = OpenSoftware()
            self.assertFalse(opener.setLocation(""))
            self.assertTrue(opener.setLocation("/Applications/Safari.app"))
            self.assertTrue(opener.open())
            mock_popen.assert_called_once_with(["open", "/Applications/Safari.app"])


class TestAudioData(unittest.TestCase):
    def test_sound_streams_return_bytes_io(self):
        micro = get_micro_sound_stream()
        bip = get_bip_sound_stream()
        self.assertGreater(len(micro.getvalue()), 0)
        self.assertGreater(len(bip.getvalue()), 0)


if __name__ == "__main__":
    unittest.main()
