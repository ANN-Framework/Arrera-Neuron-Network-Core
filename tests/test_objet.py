import os
import sys
import tempfile
import unittest
from unittest.mock import MagicMock, patch

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from objet.CArreraDownload import CArreraDownload
from objet.CHGit import CHGit
from objet.CHsearchDoc import CHsearchDoc
from objet.arreradocument import CArreraDocx
from objet.arreratableur import CArreraTableur


class TestCHsearchDoc(unittest.TestCase):
    @patch("objet.CHsearchDoc.w.open")
    def test_doc_searches(self, mock_wb):
        sd = CHsearchDoc()
        self.assertTrue(sd.searchDevDoc("asyncio"))
        self.assertTrue(sd.searchMicrosoft("win32"))
        self.assertTrue(sd.searchPython("unittest"))
        self.assertEqual(mock_wb.call_count, 3)


class TestCArreraDownload(unittest.TestCase):
    @patch("objet.CArreraDownload.yt_dlp.YoutubeDL")
    def test_download_modes_and_execution(self, mock_ydl_cls):
        with tempfile.TemporaryDirectory() as tmp_dir:
            dl = CArreraDownload()
            self.assertIn("1", dl.getMode())
            self.assertFalse(dl.setMode(99))
            self.assertTrue(dl.setMode(1))
            self.assertTrue(dl.setMode(2))
            self.assertFalse(dl.setDownloadFolderDur(""))
            self.assertTrue(dl.setDownloadFolderDur(tmp_dir))
            self.assertFalse(dl.setURL(""))
            self.assertTrue(dl.setURL("https://youtube.com/watch?v=abc"))
            self.assertTrue(dl.download())
            mock_ydl_cls.return_value.__enter__.return_value.download.assert_called_once()


class TestArreraDocument(unittest.TestCase):
    def test_docx_and_odt_read_write(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            docx_path = os.path.join(tmp_dir, "test.docx")
            doc = CArreraDocx(docx_path)
            self.assertTrue(doc.writeEcrase("Ligne 1"))
            self.assertTrue(doc.writeNoEcrase("Ligne 2"))
            content = doc.read()
            self.assertIn("Ligne 1", content)
            self.assertIn("Ligne 2", content)

            odt_path = os.path.join(tmp_dir, "test.odt")
            odt = CArreraDocx(odt_path)
            self.assertTrue(odt.writeEcrase("Texte ODT"))
            self.assertTrue(odt.writeNoEcrase("Suite ODT"))
            self.assertIn("Texte ODT", odt.read())


class TestArreraTableur(unittest.TestCase):
    def test_tableur_crud_and_formulas(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            xlsx_path = os.path.join(tmp_dir, "sheet.xlsx")
            tab = CArreraTableur(xlsx_path)
            self.assertTrue(tab.write("A1", 10))
            self.assertTrue(tab.write("A2", 20))
            self.assertTrue(tab.somme("A3", "A1", "A2"))
            self.assertTrue(tab.moyenne("A4", "A1", "A2"))
            self.assertTrue(tab.comptage("A5", "A1", "A2"))
            self.assertTrue(tab.minimun("A6", "A1", "A2"))
            self.assertTrue(tab.maximun("A7", "A1", "A2"))
            self.assertTrue(tab.deleteValeur("A7"))
            self.assertTrue(tab.saveFile())
            data = tab.read()
            self.assertIsNotNone(data)
            self.assertEqual(data["A1"], 10)
            tab.closeFile()


class TestCHGit(unittest.TestCase):
    @patch("objet.CHGit.shutil.which", return_value="/usr/bin/git")
    @patch("objet.CHGit.subprocess.run")
    def test_git_operations(self, mock_run, mock_which):
        mock_run.return_value = MagicMock(returncode=0, stdout="ok", stderr="")
        git = CHGit()
        self.assertTrue(git.checkGitInstalled())

        with tempfile.TemporaryDirectory() as tmp_dir:
            os.makedirs(os.path.join(tmp_dir, ".git"))
            self.assertTrue(git.isGitRepo(tmp_dir))
            self.assertTrue(git.initRepo(tmp_dir))
            self.assertEqual(git.getStatus(tmp_dir), "ok")
            self.assertTrue(git.addFiles(tmp_dir))
            self.assertTrue(git.commit(tmp_dir, "test commit"))
            self.assertEqual(git.getBranches(tmp_dir), "ok")
            self.assertEqual(git.getLastLogs(tmp_dir), "ok")
            self.assertTrue(git.createBranch(tmp_dir, "feat"))
            self.assertTrue(git.switchBranch(tmp_dir, "feat"))
            self.assertEqual(git.getLastOutput(), "ok")


if __name__ == "__main__":
    unittest.main()
