import asyncio
import os
import sys
import time
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.append(os.path.abspath('docs/4. Synchronization and Coordination'))
import ex_4_1 as ex1
import ex_4_2 as ex2
import ex_4_3 as ex3
import ex_4_4 as ex4
import ex_4_5 as ex5


class TestEx1AsyncTask(unittest.TestCase):
    @patch('asyncio.sleep', return_value=None)
    def test_task(self, mock_sleep):
        """Test task function."""
        ex1.value = 0

        asyncio.run(ex1.task())
        self.assertEqual(ex1.value, 1)

        asyncio.run(ex1.task())
        self.assertEqual(ex1.value, 2)

        mock_sleep.assert_called_with(0.01)

    def test_main_success(self):
        """Test main function"""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex1.main())
            mocked_print.assert_any_call(1)


class TestEx2AsyncTask(unittest.TestCase):
    @patch('asyncio.sleep', return_value=None)
    def test_task(self, mock_sleep):
        """Test task function."""
        ex2.value = 0
        lock = asyncio.Lock()
        asyncio.run(ex2.task(lock))
        self.assertEqual(ex2.value, 1)

        asyncio.run(ex2.task(lock))
        self.assertEqual(ex2.value, 2)

        mock_sleep.assert_called_with(0.00)

    def test_main_success(self):
        """Test main function"""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex2.main())
            mocked_print.assert_any_call(10000)


class TestEx3Semaphore(unittest.IsolatedAsyncioTestCase):
    @patch('asyncio.sleep', return_value=None)
    async def test_limited_resource(self, mock_sleep):
        """Test limited resource function."""
        sem = asyncio.Semaphore(2)
        with patch('builtins.print') as mocked_print:
            await ex3.limited_resource(sem)
            mocked_print.assert_any_call("Accessing limited resource")
            mocked_print.assert_any_call("Finished using limited resource")

        mock_sleep.assert_called_with(1)

    def test_main_success(self):
        """Test main function"""
        with patch('builtins.print') as mocked_print:
            time_start = time.time()
            asyncio.run(ex3.main())
            time_taken = time.time() - time_start

            self.assertLess(time_taken, 3)
            self.assertLess(2, time_taken)

            mocked_print.assert_any_call("Accessing limited resource")
            mocked_print.assert_any_call("Finished using limited resource")


class TestEx4Barrier(unittest.TestCase):
    def test_example_barrier(self):
        """Test example barrier function."""
        printed = []

        def capture(*args, **kwargs):
            # Snapshot now. The mock would keep the Barrier object, whose
            # repr changes again before the test can read it.
            printed.append(str(args[0]) if args else '')

        with patch('builtins.print', side_effect=capture):
            asyncio.run(ex4.example_barrier())

        self.assertEqual(len(printed), 4)
        expected_output = [
            '[filling, waiters:2/3]',
            '[draining, waiters:0/3]',
            'barrier passed',
            '[filling, waiters:0/3]',
        ]
        for out, expected in zip(printed, expected_output):
            self.assertIn(expected, out)


class TestEx5EventWaiter(unittest.IsolatedAsyncioTestCase):
    async def test_waiter(self):
        """Test waiter(event) function."""
        event = asyncio.Event()
        with patch('builtins.print') as mock_print:
            time_start = time.time()
            waiter_task = asyncio.create_task(ex5.waiter(event))
            event.set()
            await waiter_task
            time_taken = time.time() - time_start
            self.assertLess(time_taken, 0.01)

            mock_print.assert_any_call("waiting for it ...")
            mock_print.assert_any_call("... got it!")

    def test_main(self):
        with patch('builtins.print') as mock_print:
            time_start = time.time()
            asyncio.run(ex5.main())
            time_taken = time.time() - time_start
            self.assertGreater(time_taken, 1)

            mock_print.assert_any_call("waiting for it ...")
            mock_print.assert_any_call("... got it!")


if __name__ == '__main__':
    unittest.main()
