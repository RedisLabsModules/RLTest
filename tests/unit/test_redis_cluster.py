import os
import shutil
import tempfile
from unittest import TestCase
from unittest.mock import Mock, call, patch

from RLTest.env import Defaults
from RLTest.redis_cluster import ClusterEnv
from tests.unit.test_common import REDIS_BINARY
from tests.unit.test_common import TLS_CERT, TLS_KEY, TLS_CACERT


class TestClusterEnv(TestCase):

    def setUp(self):
        # Create a temporary directory
        self.test_dir = tempfile.mkdtemp()

        # Create a temporary directory
        self.test_dir = tempfile.mkdtemp()

    def tearDown(self):
        pass
        # Remove the directory after the test
        shutil.rmtree(self.test_dir)

    def test_print_env_data(self):
        pass

    @patch('RLTest.redis_cluster.time.sleep')
    def test_wait_cluster(self, sleep):
        env = ClusterEnv(shardsCount=0, **Defaults().getKwargs())
        env.shards = [Mock(), Mock()]
        env._countOk = Mock(side_effect=[1, 2, 2])
        env._countAgreeSlots = Mock(side_effect=[2, 1, 2])
        env.waitCluster(verbose=False)
        self.assertEqual(sleep.call_args_list, [call(0.01), call(0.02)])
        for shard in env.shards:
            shard.getConnection().execute_command.assert_called_once_with('SEARCH.CLUSTERREFRESH')

    def test_start_env(self):
        env = ClusterEnv(shardsCount=0, **Defaults().getKwargs())
        env.shards = [Mock(redisVersion=70000), Mock(redisVersion=60200)]
        commands = Mock()
        for i, shard in enumerate(env.shards):
            shard.getMasterPort.return_value = 7000 + i
            shard.getConnection.return_value.execute_command = commands
        env.waitCluster = Mock()
        env.startEnv()
        self.assertEqual(commands.call_args_list, [
            call('CLUSTER', 'ADDSLOTSRANGE', 0, 8192),
            call('CLUSTER', 'ADDSLOTS', *range(8193, 16384)),
            call('CLUSTER', 'MEET', '127.0.0.1', 7001),
            call('CLUSTER', 'MEET', '127.0.0.1', 7000),
        ])
        env.waitCluster.assert_called_once()

    def test_stop_env(self):
        pass

    def test_start_stop_env(self):
        default_args = Defaults().getKwargs()
        default_args['dbDirPath'] = self.test_dir
        cluster_env = ClusterEnv(shardsCount=1, redisBinaryPath=REDIS_BINARY, outputFilesFormat='%s-test',
                                 randomizePorts=Defaults.randomize_ports, **default_args)
        cluster_env.startEnv()
        # check that calling twice does not affect
        cluster_env.startEnv()
        cluster_env.stopEnv()

    def test_get_connection(self):
        pass

    def test_get_cluster_connection(self):
        pass

    def test_get_slave_connection(self):
        pass

    def test_get_master_nodes_list(self):
        pass

    def test_get_ossmaster_nodes_connection_list(self):
        pass

    def test_flush(self):
        pass

    def test_dump_and_reload(self):
        pass

    def test_broadcast(self):
        pass

    def test_check_exit_code(self):
        pass

    def test_is_up(self):
        default_args = Defaults().getKwargs()
        default_args['dbDirPath'] = self.test_dir
        cluster_env = ClusterEnv(shardsCount=1, redisBinaryPath=REDIS_BINARY, outputFilesFormat='%s-test',
                                 randomizePorts=Defaults.randomize_ports, **default_args)
        cluster_env.startEnv()
        cluster_env.stopEnv()

    def test_is_unix_socket(self):
        default_args = Defaults().getKwargs()
        default_args['dbDirPath'] = self.test_dir
        cluster_env = ClusterEnv(shardsCount=1, redisBinaryPath=REDIS_BINARY, outputFilesFormat='%s-test',
                                 randomizePorts=Defaults.randomize_ports, **default_args)
        cluster_env.startEnv()
        assert cluster_env.isUnixSocket() == False
        cluster_env.stopEnv()

    def test_is_tcp(self):
        default_args = Defaults().getKwargs()
        default_args['dbDirPath'] = self.test_dir
        cluster_env = ClusterEnv(shardsCount=1, redisBinaryPath=REDIS_BINARY, outputFilesFormat='%s-test',
                                 randomizePorts=Defaults.randomize_ports, **default_args)
        cluster_env.startEnv()
        assert cluster_env.isTcp() == True
        cluster_env.stopEnv()

    def test_is_tls(self):
        default_args = Defaults().getKwargs()
        default_args['dbDirPath'] = self.test_dir
        cluster_env = ClusterEnv(shardsCount=1, redisBinaryPath=REDIS_BINARY, outputFilesFormat='%s-test',
                                 randomizePorts=Defaults.randomize_ports, **default_args)
        # cluster_env.startEnv()
        assert cluster_env.isTLS() == False
        cluster_env.stopEnv()
        if not os.path.isfile(TLS_CERT) or not os.path.isfile(TLS_KEY) or not os.path.isfile(TLS_CACERT):
            self.skipTest("missing required tls files")
        default_args['useTLS'] = True
        default_args['tlsCertFile'] = TLS_CERT
        default_args['tlsKeyFile'] = TLS_KEY
        default_args['tlsCaCertFile'] = TLS_CACERT
        tls_cluster_env = ClusterEnv(shardsCount=1, redisBinaryPath=REDIS_BINARY, outputFilesFormat='%s-test',
                                     randomizePorts=Defaults.randomize_ports, **default_args)
        tls_cluster_env.startEnv()
        assert tls_cluster_env.isTLS() == True
        tls_cluster_env.stopEnv()

    def test_exists(self):
        pass

    def test_hmset(self):
        pass

    def test_keys(self):
        pass

    def test_connection_by_key(self):
        shardsCount = 3
        default_args = Defaults().getKwargs()
        default_args['dbDirPath'] = self.test_dir
        cluster_env = ClusterEnv(shardsCount=shardsCount, redisBinaryPath=REDIS_BINARY, outputFilesFormat='%s-test',
                                 randomizePorts=Defaults.randomize_ports, **default_args)
        cluster_env.startEnv()
        for i in range(shardsCount):
            key = 'x{%i}' % i
            con = cluster_env.getConnectionByKey(key, "set")
            assert(con.set(key, "1"))
        cluster_env.stopEnv()

    def test_add_shard_to_cluster(self):
        shardsCount = 3
        default_args = Defaults().getKwargs()
        default_args['dbDirPath'] = self.test_dir
        cluster_env = ClusterEnv(shardsCount=shardsCount, redisBinaryPath=REDIS_BINARY, outputFilesFormat='%s-test',
                                 randomizePorts=Defaults.randomize_ports, **default_args)
        cluster_env.startEnv()
        cluster_env.addShardToCluster(REDIS_BINARY, '%s-test', **default_args)
        assert cluster_env.shardsCount == shardsCount+1
        new_shard_conn = cluster_env.getConnection(shardId=4)
        assert new_shard_conn.ping()
        assert new_shard_conn.cluster('info')['cluster_state'] == 'ok'
        cluster_env.stopEnv()
