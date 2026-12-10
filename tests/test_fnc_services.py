import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from fnc.fncMail import fncMail
from fnc.fonctionActu import fncActualiter
from fnc.fonctionArreraDownload import fncArreraVideoDownload
from fnc.fonctionArreraWork import fncArreraWork
from fnc.fonctionBrief import fncBrief
from fnc.fonctionGPS import fncGPS
from fnc.fonctionLecture import fncLecture
from fnc.fonctionMeteo import fncMeteo
from fnc.fonctionOrthographe import fncOrthographe
from fnc.fonctionRadio import fncRadio
from fnc.fonctionTraduction import fncTraduction


class TestFncTraduction(unittest.TestCase):
    def test_languages_and_translate(self):
        ft = fncTraduction(MagicMock())
        self.assertIn("francais", ft.getLang())
        self.assertIn("fr", ft.getLangCode())
        self.assertEqual(ft.getLangAndLangCode()["anglais"], "en")
        self.assertIsNone(ft.tranlate("bonjour"))

        with patch("fnc.fonctionTraduction.Translator") as mock_tr:
            mock_tr.return_value.translate.return_value = "hello"
            self.assertTrue(ft.setTranlator("en", "fr"))
            self.assertEqual(ft.tranlate("bonjour"), "hello")


class TestFncOrthographe(unittest.TestCase):
    @patch("fnc.fonctionOrthographe.pyperclip.copy")
    def test_orthographe_correction_and_copy(self, mock_copy):
        mock_gest = MagicMock()
        mock_ia = mock_gest.getGestIA.return_value
        mock_ia.load_help.return_value = True
        mock_ia.correted_text.return_value = True
        mock_ia.get_reponse_ia.return_value = "Bonjour tout le monde."

        fo = fncOrthographe(mock_gest)
        self.assertTrue(fo.getToolLaunched())
        self.assertFalse(fo.corrected_text(""))
        self.assertFalse(fo.copyCorrections())

        self.assertTrue(fo.corrected_text("Bonjor tout le mond."))
        self.assertEqual(fo.get_text_no_corrected(), "Bonjor tout le mond.")
        self.assertEqual(fo.getCorrections(), "Bonjour tout le monde.")
        self.assertTrue(fo.copyCorrections())
        mock_copy.assert_called_once_with("Bonjour tout le monde.")


class TestFncMail(unittest.TestCase):
    @patch("fnc.fncMail.pyperclip.copy")
    def test_mail_create_correct_reply_and_copy(self, mock_copy):
        mock_gest = MagicMock()
        mock_gest.getUserConf.return_value.getFirstnameUser.return_value = "Baptiste"
        mock_gest.getUserConf.return_value.getLastnameUser.return_value = "Pauchet"
        mock_ia = mock_gest.getGestIA.return_value
        mock_ia.get_ia_is_enable.return_value = True
        mock_ia.create_mail.return_value = {"objet": "Réunion", "corps": "Bonjour,\nCordialement,\nBaptiste Pauchet"}
        mock_ia.correct_mail.return_value = {"objet": "Réunion", "corps": "Corps corrigé"}
        mock_ia.reply_mail.return_value = {"objet": "Re: Réunion", "corps": "Bien reçu."}

        fm = fncMail(mock_gest)
        self.assertTrue(fm.getToolLaunched())
        self.assertFalse(fm.action_mail("create", ""))
        self.assertTrue(fm.action_mail("creer", "Réunion", "Demain 10h"))
        self.assertEqual(fm.get_objet(), "Réunion")
        self.assertIn("Baptiste Pauchet", fm.get_corps())
        self.assertIn("Objet : Réunion", fm.get_mail_complet())
        self.assertTrue(fm.copy_objet())
        self.assertTrue(fm.copy_mail_complet())

        self.assertTrue(fm.action_mail("corriger", "Réunion", "Bonjor"))
        self.assertEqual(fm.get_corps(), "Corps corrigé")

        self.assertTrue(fm.action_mail("repondre", "Réunion", "Dispo ?", "Oui"))
        self.assertEqual(fm.get_corps(), "Bien reçu.")
        self.assertFalse(fm.action_mail("unknown"))


class TestFncLecture(unittest.TestCase):
    def test_read_and_thread_state(self):
        mock_gest = MagicMock()
        fl = fncLecture(mock_gest)
        self.assertFalse(fl.getStatTheard())
        self.assertFalse(fl.stop())
        fl.read("Bonjour")
        # Wait briefly for daemon thread to invoke say
        mock_gest.getArrVoice.return_value.say.assert_called

        # When a thread is active, stop() calls stop_say() and returns True
        with patch.object(fl, "getStatTheard", return_value=True):
            self.assertTrue(fl.stop())
            mock_gest.getArrVoice.return_value.stop_say.assert_called_once()


class TestFncRadio(unittest.TestCase):
    @patch("fnc.fonctionRadio.RadioBrowser")
    @patch("fnc.fonctionRadio.vlc.MediaPlayer")
    def test_radio_start_and_stop(self, mock_vlc, mock_rb):
        mock_rb.return_value.search.return_value = [{"url": "https://stream.test/radio.mp3"}]
        mock_gest = MagicMock()
        mock_gest.getNetworkObjet.return_value.getEtatInternet.return_value = True

        fr = fncRadio(mock_gest)
        self.assertFalse(fr.getRadioRunning())
        self.assertTrue(fr.startEurope1())
        self.assertTrue(fr.getRadioRunning())
        self.assertTrue(fr.stop())
        self.assertFalse(fr.getRadioRunning())


class TestFncDownload(unittest.TestCase):
    @patch("fnc.fonctionArreraDownload.CArreraDownload")
    def test_download_wrapper(self, mock_dl_cls):
        mock_dl = mock_dl_cls.return_value
        mock_dl.setDownloadFolderDur.return_value = True
        mock_dl.setMode.return_value = True
        mock_dl.setURL.return_value = True
        mock_dl.download.return_value = True
        mock_dl.getMode.return_value = "1-Video, 2-Audio"

        mock_gest = MagicMock()
        mock_gest.getEmplacementDownload.return_value = "/tmp/dl"

        fd = fncArreraVideoDownload(mock_gest)
        self.assertEqual(fd.getAllMode(), "1-Video, 2-Audio")
        self.assertFalse(fd.downloadDirectely(1, ""))
        self.assertTrue(fd.downloadDirectely(1, "https://youtube.com/watch?v=123"))


class TestFncGPSAndMeteo(unittest.TestCase):
    @patch("fnc.fonctionGPS.webbrowser.open")
    @patch("fnc.fonctionGPS.requests.get")
    def test_gps_methods(self, mock_get, mock_wb):
        mock_gest = MagicMock()
        mock_gest.getNetworkObjet.return_value.getEtatInternet.return_value = True
        mock_gest.getOSObjet.return_value.osWindows.return_value = False
        mock_gest.getOSObjet.return_value.osLinux.return_value = False
        mock_gest.getOSObjet.return_value.osMac.return_value = True

        resp_addr = MagicMock()
        resp_addr.json.return_value = {"address": {"city": "Paris", "postcode": "75001"}}
        resp_dept = MagicMock()
        resp_dept.json.return_value = [{"departement": {"code": "75"}}]
        mock_get.side_effect = [resp_addr, resp_dept]

        gps = fncGPS(mock_gest)
        self.assertTrue(gps.launchGoogleMapItinerary("Paris", "Lyon"))
        mock_wb.assert_called_once()
        self.assertEqual(gps.getTownWithLatitudeAndLongitude("48.85", "2.35"), "Paris")
        self.assertEqual(gps.getFrenchDepartementWithTown("Paris"), "75")

    @patch("fnc.fonctionMeteo.MeteoFranceClient")
    def test_meteo_current_and_alerts(self, mock_mf_cls):
        mock_client = mock_mf_cls.return_value
        place = MagicMock()
        place.name = "Paris"
        place.admin = "75"
        mock_client.search_places.return_value = [place]
        forecast = MagicMock()
        forecast.current_forecast = {
            "T": {"value": 18.5},
            "humidity": 55,
            "weather": {"desc": "Ensoleillé", "icon": "p1j"},
        }
        forecast.daily_forecast = [
            {},
            {"T": {"max": 20}, "humidity": {"max": 60}, "weather12H": {"desc": "Clair", "icon": "p1j"}},
        ]
        mock_client.get_forecast_for_place.return_value = forecast
        alerts = MagicMock()
        alerts.domain_max_color = {"1": "Vert"}
        alerts.get_domain_phenoms_max_colors.return_value = []
        mock_client.get_warning_current_phenomenons.return_value = alerts

        mock_gest = MagicMock()
        mock_gest.getNetworkObjet.return_value.getEtatInternet.return_value = True
        mock_gps = MagicMock()

        meteo = fncMeteo(mock_gest, mock_gps)
        self.assertTrue(meteo.weather_current("custom", "Paris"))
        self.assertEqual(meteo.getNameTown(), "Paris")
        self.assertEqual(meteo.getTemperature(), 18.5)
        self.assertEqual(meteo.getHumidity(), 55)
        self.assertEqual(meteo.getDescription(), "Ensoleillé")
        self.assertEqual(meteo.getIcon(), "p1j")


class TestFncActu(unittest.TestCase):
    @patch("fnc.fonctionActu.requests.get")
    @patch("fnc.fonctionActu.feedparser.parse")
    def test_actu_fetch_and_clear(self, mock_parse, mock_get):
        mock_get.return_value = MagicMock(status_code=200, content=b"<rss/>")
        mock_parse.return_value = MagicMock(
            entries=[MagicMock(title="Titre Test", link="https://ex.com")]
        )
        mock_gest = MagicMock()
        mock_gest.getNetworkObjet.return_value.getEtatInternet.return_value = True
        mock_gest.getGestIA.return_value.get_ia_is_enable.return_value = False
        mock_gest.getGestIA.return_value.deduplicate_actu.return_value = [{"titre": "Titre Test", "source": "Test"}]

        actu = fncActualiter(mock_gest)
        self.assertTrue(actu.setActu(limit=1))
        self.assertGreater(len(actu.getActu()), 0)
        self.assertIsInstance(actu.get_actu_say(), list)
        actu.clear_articles()
        self.assertIsInstance(actu.getActu(), list)


class TestFncArreraWork(unittest.TestCase):
    def test_project_and_file_operations(self):
        with tempfile.TemporaryDirectory() as tmp_work:
            mock_gest = MagicMock()
            mock_gest.getWorkEmplacement.return_value = tmp_work
            mock_gest.getGestFNC.return_value.initTaskProject.return_value = MagicMock()

            work = fncArreraWork(mock_gest)
            self.assertEqual(work.getListProjet(), [])
            self.assertTrue(work.createProjet("MonProjet"))
            self.assertIn("MonProjet", work.getListProjet())
            self.assertTrue(work.getEtatProject())
            self.assertEqual(work.getNameProjet(), "MonProjet")
            self.assertTrue(work.closeProjet())
            self.assertTrue(work.openProjet("MonProjet"))

            self.assertTrue(work.createFolderProject("docs"))
            self.assertTrue(work.writeFileProject("docs/note.txt", "contenu"))
            self.assertEqual(work.readFileProject("docs/note.txt"), "contenu")
            # Path traversal must be blocked
            self.assertFalse(work.writeFileProject("../evil.txt", "nope"))

            ok, out = work.executeCommandProject("echo hello")
            self.assertTrue(ok)
            self.assertIn("hello", out)
            self.assertTrue(work.closeProjet())


class TestFncBrief(unittest.TestCase):
    def test_brief_methods(self):
        mock_gest = MagicMock()
        mock_gest.getEtatLieuDomicile.return_value = False
        mock_gest.getEtatLieuTravail.return_value = False
        mock_fnc = mock_gest.getGestFNC.return_value
        mock_fnc.getFNCMeteo.return_value.weather_morning.return_value = True
        mock_fnc.getFNCMeteo.return_value.getNameTown.return_value = "Paris"
        mock_fnc.getFNCMeteo.return_value.getTemperature.return_value = 15
        mock_fnc.getFNCMeteo.return_value.getDescription.return_value = "Nuageux"
        mock_fnc.getFNCTask.return_value.getNbTaskToday.return_value = 1
        mock_fnc.getFNCTask.return_value.getListTaskToday.return_value = ["T1"]
        mock_fnc.getFNCTask.return_value.getNbTaskLate.return_value = 0
        mock_fnc.getFNCTask.return_value.getListTaskLate.return_value = []
        mock_fnc.getFNCActu.return_value.setActu.return_value = True
        mock_fnc.getFNCActu.return_value.getActu.return_value = [{"titre": "Actu 1", "source": "FranceInfo"}]

        brief = fncBrief(mock_gest)
        self.assertEqual(brief.format_brief_for_read(), "")

        th_meteo, th_task, th_actu = brief.morning_brief()
        th_meteo.join(timeout=2)
        th_task.join(timeout=2)
        th_actu.join(timeout=2)

        self.assertIsInstance(brief.get_data_meteo(), dict)
        self.assertIsInstance(brief.get_data_task(), dict)
        self.assertIsInstance(brief.get_data_actu(), dict)

        formatted = brief.format_brief_for_read()
        self.assertIn("Météo :", formatted)
        self.assertIn("Paris", formatted)
        self.assertIn("Tâches :", formatted)
        self.assertIn("Actualités :", formatted)
        self.assertIn("Actu 1 de FranceInfo", formatted)


if __name__ == "__main__":
    unittest.main()
