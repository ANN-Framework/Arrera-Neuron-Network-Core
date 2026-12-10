import json
import math
import os
import sys
import tempfile
import unittest
from datetime import date, datetime, timedelta
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from fnc.fonctionCalculatrice import fncCalculatrice
from fnc.fonctionCalendar import fncCalendar
from fnc.fonctionCodeHelp import fncCodehelp
from fnc.fonctionHorloge import fncHorloge
from fnc.fonctionOPEN import fonctionOpen
from fnc.fonctionRecherche import fncArreraSearch
from fnc.fonctionTache import fncArreraTache
from librairy.arrera_date import CArreraDate


class TestFncCalculatrice(unittest.TestCase):
    def setUp(self):
        self.calc = fncCalculatrice(MagicMock())

    def test_basic_operations(self):
        self.assertEqual(self.calc.adition(4, 3), 7)
        self.assertEqual(self.calc.soustraction(10, 4), 6)
        self.assertEqual(self.calc.multiplication(3, 5), 15)
        self.assertEqual(self.calc.divsion(10, 2), 5.0)
        self.assertIsNone(self.calc.divsion(10, 0))
        self.assertEqual(self.calc.puissance(2, 3), 8)
        self.assertEqual(self.calc.modulo(10, 3), 1)
        self.assertIsNone(self.calc.modulo(10, 0))
        self.assertAlmostEqual(self.calc.racine(9, 2), 3.0)
        self.assertIsNone(self.calc.racine(-1, 2))
        self.assertIsNone(self.calc.racine(9, 0))

    def test_complex_operations(self):
        self.calc.setComplexNb(1, 2, 3, 4)
        self.assertEqual(self.calc.recuperationNb1Complex(), "(1+2j)")
        self.assertEqual(self.calc.recuperationNb2Complex(), "(3+4j)")
        self.assertEqual(self.calc.aditionNbComplex(), complex(4, 6))
        self.assertEqual(self.calc.soustrationNbComplex(), complex(-2, -2))
        self.assertEqual(self.calc.multiplicationNbComplex(), complex(-5, 10))
        self.assertEqual(self.calc.divisionNbComplex(), complex(1, 2) / complex(3, 4))

    def test_pythagore(self):
        self.calc.setNbPythagore(3, 4)
        self.assertAlmostEqual(self.calc.theoremePythagore(), 5.0)
        self.assertEqual(self.calc.getCalculePythagore(), "math.sqrt(3**2+4**2)")

        self.calc.setNbPythagore(5, 3)
        self.assertAlmostEqual(self.calc.reciproquePythagore(), 4.0)
        self.assertEqual(self.calc.getCalculePythagore(), "math.sqrt(5**2-3**2)")


class TestFncHorloge(unittest.TestCase):
    def setUp(self):
        self.horloge = fncHorloge(MagicMock())

    def test_chrono_and_formatting(self):
        self.assertFalse(self.horloge.getStatChrono())
        self.assertEqual(self.horloge.getTimeChrono(), 0.0)
        self.assertFalse(self.horloge.stopChrono())

        self.assertTrue(self.horloge.startChrono())
        self.assertTrue(self.horloge.getStatChrono())
        self.assertFalse(self.horloge.startChrono())
        self.assertGreaterEqual(self.horloge.getTimeChrono(), 0.0)
        self.assertTrue(self.horloge.stopChrono())
        self.assertTrue(self.horloge.resetChrono())

        self.assertEqual(self.horloge.formatTemps(125), "02:05")
        self.assertRegex(self.horloge.getHorloge(), r"^\d{2}:\d{2}:\d{2}$")

    def test_minuteur(self):
        self.assertFalse(self.horloge.getStatMinuteur())
        self.assertIsNone(self.horloge.getTimeMinuteur())
        self.assertTrue(self.horloge.startMinuteur(10))
        self.assertTrue(self.horloge.getStatMinuteur())
        self.assertIsNotNone(self.horloge.getTimeMinuteur())
        self.assertFalse(self.horloge.startMinuteur(10))
        self.horloge.stopMinuteur()
        self.assertFalse(self.horloge.getStatMinuteur())


class TestFncArreraTache(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.task_file = os.path.join(self.tmp_dir.name, "tasks.json")
        with open(self.task_file, "w", encoding="utf-8") as f:
            json.dump({}, f)
        self.tache = fncArreraTache(MagicMock(), CArreraDate(), self.task_file)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_task_lifecycle_and_filters(self):
        today = date.today()
        yesterday = today - timedelta(days=1)

        self.assertFalse(self.tache.addTask(""))
        self.assertTrue(self.tache.addTask("Faire tests", today, "Unitaire"))
        self.assertFalse(self.tache.addTask("Faire tests", today, "Doublon"))
        self.assertTrue(self.tache.addTask("Ancienne", yesterday, "Retard"))

        self.assertEqual(self.tache.getNbAllTask(), 2)
        self.assertEqual(self.tache.getNbTaskNoFinish(), 2)
        self.assertEqual(self.tache.getNbTaskFinish(), 0)
        self.assertTrue(self.tache.checkDateTask("Faire tests"))
        self.assertEqual(self.tache.getListTaskToday(), ["Faire tests"])
        self.assertEqual(self.tache.getNbTaskToday(), 1)
        self.assertTrue(self.tache.checkTaskLate("Ancienne"))
        self.assertEqual(self.tache.getListTaskLate(), ["Ancienne"])
        self.assertEqual(self.tache.getNbTaskLate(), 1)

        self.assertTrue(self.tache.finishTask("Faire tests"))
        self.assertEqual(self.tache.getFinishTask(), ["Faire tests"])
        self.assertEqual(self.tache.getNbTaskFinish(), 1)
        self.assertTrue(self.tache.unfinishTask("Faire tests"))
        self.assertEqual(self.tache.getNbTaskNoFinish(), 2)

        self.assertTrue(self.tache.delTask("Ancienne"))
        self.assertFalse(self.tache.delTask("Inexistante"))
        self.assertEqual(self.tache.getAllTask(), ["Faire tests"])


class TestFncCalendar(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.event_file = os.path.join(self.tmp_dir.name, "events.json")
        with open(self.event_file, "w", encoding="utf-8") as f:
            json.dump([], f)

        mock_gest = MagicMock()
        mock_gest.getEmplacementFileAgenda.return_value = self.event_file
        self.cal = fncCalendar(mock_gest)

    def tearDown(self):
        self.tmp_dir.cleanup()

    def test_calendar_events(self):
        today = datetime.now().date()
        self.assertTrue(self.cal.addEventToCalendar("Reunion", today, "10:00", "Sync", "Bureau", False))
        self.assertIn("Reunion", self.cal.getAllEvents())
        info = self.cal.getInformationEvent("Reunion")
        self.assertEqual(info["heure"], "10:00")
        self.assertIn("Reunion", self.cal.checkDateDayEvent())
        self.assertIn("Reunion", self.cal.checkEventWithDate(today.isoformat()))
        self.assertTrue(self.cal.delEvent("Reunion"))
        self.assertFalse(self.cal.delEvent("Inexistant"))


class TestFncOpen(unittest.TestCase):
    @patch("fnc.fonctionOPEN.wb.open")
    @patch("fnc.fonctionOPEN.OpenSoftware")
    def test_open_soft_and_websites(self, mock_os_cls, mock_wb):
        mock_os = mock_os_cls.return_value
        mock_os.setLocation.return_value = True
        mock_os.open.return_value = True

        mock_gest = MagicMock()
        mock_gest.getSocketObjet.return_value = None
        mock_gest.getUserConf.return_value.getSoft.return_value = {"firefox": "/Applications/Firefox.app"}
        mock_gest.getDictionnaireWeb.return_value = {"google": "https://google.com"}
        mock_gest.getNetworkObjet.return_value.getEtatInternet.return_value = True

        fo = fonctionOpen(mock_gest)
        self.assertEqual(fo.openSoft("firefox"), 1)
        self.assertEqual(fo.openSoft("unknown"), 0)
        self.assertTrue(fo.openSoftAssistant("firefox"))
        self.assertFalse(fo.openSoftAssistant("unknown"))
        self.assertFalse(fo.openSoftSocket("firefox"))

        self.assertEqual(fo.openSaveWebSite("google"), 1)
        self.assertEqual(fo.openSaveWebSite("unknown"), 0)
        self.assertTrue(fo.openSaveWebSiteAssistant("google"))
        self.assertEqual(fo.openWebSite("https://example.com"), 1)
        mock_wb.assert_called()


class TestFncRecherche(unittest.TestCase):
    @patch("fnc.fonctionRecherche.webbrowser.open")
    def test_search_engines(self, mock_wb):
        mock_gest = MagicMock()
        mock_gest.getNetworkObjet.return_value.getEtatInternet.return_value = True
        mock_gest.getMoteurRechercheDefault.return_value = "google"

        sr = fncArreraSearch(mock_gest)
        self.assertTrue(sr.search("python"))
        self.assertTrue(sr.googleSearch("python"))
        self.assertTrue(sr.duckduckgoSearch("python"))
        self.assertTrue(sr.qwantSearch("python"))
        self.assertTrue(sr.ecosiaSearch("python"))
        self.assertTrue(sr.bingSearch("python"))
        self.assertTrue(sr.perplexitySearch("python"))
        self.assertTrue(sr.braveSearch("python"))
        self.assertTrue(sr.amazonSearch("clavier"))
        self.assertTrue(sr.bigRecherche("python"))
        self.assertGreaterEqual(mock_wb.call_count, 10)

        mock_gest.getNetworkObjet.return_value.getEtatInternet.return_value = False
        self.assertFalse(sr.googleSearch("python"))


class TestFncCodeHelp(unittest.TestCase):
    @patch("fnc.fonctionCodeHelp.wb.open", return_value=True)
    @patch("fnc.fonctionCodeHelp.CHGit")
    @patch("fnc.fonctionCodeHelp.CHsearchDoc")
    def test_codehelp_docs_and_git(self, mock_doc_cls, mock_git_cls, mock_wb):
        mock_doc = mock_doc_cls.return_value
        mock_doc.searchDevdoc.return_value = True
        mock_doc.searchMicrosoft.return_value = True
        mock_doc.searchPython.return_value = True

        mock_git = mock_git_cls.return_value
        mock_git.initRepo.return_value = True
        mock_git.getLastOutput.return_value = "ok"
        mock_git.getStatus.return_value = "clean"
        mock_git.addFiles.return_value = True
        mock_git.commit.return_value = True
        mock_git.getLastLogs.return_value = "log"
        mock_git.getBranches.return_value = "main"
        mock_git.createBranch.return_value = True
        mock_git.switchBranch.return_value = True

        mock_gest = MagicMock()
        mock_gest.getTokenGithub.return_value = "tok"
        mock_gest.getWorkEmplacement.return_value = "/tmp/repo"

        ch = fncCodehelp(mock_gest)
        self.assertTrue(ch.searchDocInDevDoc("asyncio"))
        self.assertTrue(ch.searchDocInMicrosoft("dotnet"))
        self.assertTrue(ch.searchDocInPython("unittest"))
        self.assertTrue(ch.searchGithub("arrera"))

        self.assertEqual(ch.gitInit(), (True, "ok"))
        self.assertEqual(ch.gitStatus(), "clean")
        self.assertEqual(ch.gitAdd(), (True, "ok"))
        self.assertEqual(ch.gitCommit("init"), (True, "ok"))
        self.assertEqual(ch.gitLog(), "log")
        self.assertEqual(ch.gitBranches(), "main")
        self.assertEqual(ch.gitCreateBranch("feat"), (True, "ok"))
        self.assertEqual(ch.gitSwitchBranch("feat"), (True, "ok"))


if __name__ == "__main__":
    unittest.main()
