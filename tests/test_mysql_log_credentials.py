import importlib.util
from pathlib import Path
import sys
import tempfile
from types import ModuleType, SimpleNamespace
import unittest
from unittest.mock import patch
from xml.etree import ElementTree


ROOT = Path(__file__).resolve().parents[1]


class ConnectorError(Exception):
    def __init__(self, errno, message):
        super().__init__(message)
        self.errno = errno


class MySQLCredentialLoggingTests(unittest.TestCase):
    def setUp(self):
        self.profile = tempfile.TemporaryDirectory()
        self.addCleanup(self.profile.cleanup)
        self.logs, self.dialogs, self.connections = [], [], []
        self.setting = ''
        self.failure = None
        self.connection = object()
        self.user = 'fixture_username'
        self.password = 'fixture_password'

        def connect(**config):
            self.connections.append(config)
            if self.failure is not None:
                raise self.failure
            return self.connection

        modules = {name: ModuleType(name) for name in
                   ('xbmc', 'xbmcgui', 'xbmcplugin', 'xbmcaddon', 'xbmcvfs',
                    'mysql', 'mysql.connector')}
        modules['xbmc'].LOGDEBUG = 0
        modules['xbmc'].log = lambda message, level: self.logs.append(message)
        modules['xbmcgui'].Dialog = lambda: SimpleNamespace(
            ok=lambda title, text: self.dialogs.append(text))
        modules['xbmcaddon'].Addon = lambda: SimpleNamespace(
            getSetting=lambda key: self.setting if key == 'mysql_log_credentials' else '',
            getLocalizedString=str)
        modules['xbmcvfs'].translatePath = lambda path: self.profile.name
        connector = modules['mysql.connector']
        connector.connect, connector.Error, connector.errorcode = connect, ConnectorError, object()
        modules['mysql'].connector = connector
        spec = importlib.util.spec_from_file_location(
            'kscleaner_common', ROOT / 'resources/lib/common.py')
        self.common = importlib.util.module_from_spec(spec)
        with patch.dict(sys.modules, modules):
            spec.loader.exec_module(self.common)
        self.common.kgenlogUpdate = self.logs.append
        self.common.printexception = lambda: self.logs.append(str(sys.exc_info()[1]))

        xml = '<advancedsettings>' + ''.join(
            '<{0}database><type>mysql</type><host>fixture.invalid</host>'
            '<port>3306</port><user>{1}</user><pass>{2}</pass>'
            '<name>fixture_{0}_db</name></{0}database>'.format(
                kind, self.user, self.password)
            for kind in ('video', 'music')) + '</advancedsettings>'
        (Path(self.profile.name) / 'advancedsettings.xml').write_text(xml)

    def test_setting_is_visible_and_defaults_on(self):
        root = ElementTree.parse(ROOT / 'resources/settings.xml')
        setting = root.find(".//setting[@id='mysql_log_credentials']")
        self.assertEqual(setting.attrib['type'], 'boolean')
        self.assertEqual(setting.findtext('default'), 'true')
        self.assertEqual(setting.find('control').attrib['type'], 'toggle')

    def exercise_db_open(self, value, expect_credentials):
        self.setting = value
        raw = 'synthetic connector detail: ' + self.user + ' ' + self.password
        for kind, opener in (('video', self.common.openKodiDB),
                             ('music', self.common.openKodiMuDB)):
            for errno in (None, 1045, 1049, 2003, 9999):
                with self.subTest(database=kind, error=errno, setting=value):
                    self.logs.clear()
                    self.dialogs.clear()
                    self.failure = None if errno is None else ConnectorError(errno, raw)
                    self.assertIs(opener('mysql'), self.connection if errno is None else None)
                    config = self.connections[-1]
                    self.assertEqual(config['user'], self.user)
                    self.assertEqual(config['password'], self.password)
                    self.assertEqual(config['database'], 'fixture_{}_db'.format(kind))
                    parser_log = self.logs[0]
                    self.assertIn('fixture.invalid', parser_log)
                    self.assertEqual(self.user in parser_log, expect_credentials)
                    self.assertEqual(self.password in parser_log, expect_credentials)
                    if errno == 1045:
                        self.assertIn('userid / password error', self.dialogs[0])
                        self.assertEqual(self.user in self.dialogs[0], expect_credentials)
                    if errno == 9999:
                        self.assertEqual(raw in self.logs[-1], expect_credentials)
                        if not expect_credentials:
                            self.assertIn('code 9999', self.logs[-1])
                    if not expect_credentials:
                        self.assertNotIn(self.user, '\n'.join(self.logs + self.dialogs))
                        self.assertNotIn(self.password, '\n'.join(self.logs + self.dialogs))

    def test_default_and_migrated_settings_keep_existing_diagnostics(self):
        for value in ('true', ''):
            self.exercise_db_open(value, True)

    def test_off_redacts_diagnostics_without_changing_connection_values(self):
        self.exercise_db_open('false', False)


    def test_unexpected_connector_exception_obeys_setting(self):
        raw = 'unexpected connector failure: {} {}'.format(self.user, self.password)
        for enabled in (True, False):
            self.setting = 'true' if enabled else 'false'
            for opener in (self.common.openKodiDB, self.common.openKodiMuDB):
                with self.subTest(enabled=enabled, opener=opener.__name__):
                    self.logs.clear()
                    self.dialogs.clear()
                    self.failure = RuntimeError(raw)
                    self.assertIsNone(opener('mysql'))
                    self.assertEqual(self.connections[-1]['user'], self.user)
                    self.assertEqual(self.connections[-1]['password'], self.password)
                    self.assertEqual(raw in self.logs, enabled)
                    self.assertTrue(any('problem opening your MySQL' in entry
                                        for entry in self.logs))
                    if not enabled:
                        self.assertNotIn(self.user, '\n'.join(self.logs + self.dialogs))
                        self.assertNotIn(self.password, '\n'.join(self.logs + self.dialogs))

    def test_unexpected_parser_exception_obeys_setting(self):
        raw = 'unexpected parser failure: {} {}'.format(self.user, self.password)
        for enabled in (True, False):
            self.setting = 'true' if enabled else 'false'
            for opener in (self.common.openKodiDB, self.common.openKodiMuDB):
                with self.subTest(enabled=enabled, opener=opener.__name__):
                    self.logs.clear()
                    self.dialogs.clear()
                    with patch.object(self.common.ET, 'fromstring', side_effect=RuntimeError(raw)):
                        self.assertIsNone(opener('mysql'))
                    self.assertFalse(self.connections)
                    self.assertEqual(raw in self.logs, enabled)
                    self.assertIn('There is a problem with your MySQL configuration',
                                  self.logs)
                    if not enabled:
                        self.assertNotIn(self.user, '\n'.join(self.logs + self.dialogs))
                        self.assertNotIn(self.password, '\n'.join(self.logs + self.dialogs))


if __name__ == '__main__':
    unittest.main()
