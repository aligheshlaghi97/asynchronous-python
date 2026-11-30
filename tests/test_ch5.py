import asyncio
import os
import sys
import time
import unittest
from unittest.mock import AsyncMock, MagicMock, patch

sys.path.append(os.path.abspath('docs/5. Advanced Techniques'))
import ex_5_1 as ex1
import ex_5_2 as ex2
import ex_5_3 as ex3
import ex_5_4 as ex4
import ex_5_5 as ex5
import ex_5_6 as ex6


class TestEx1ExceptionPropagate(unittest.TestCase):
    @patch('asyncio.sleep', return_value=None)
    def test_shorter_task(self, mock_sleep):
        """Test shorter task function."""
        with patch('builtins.print') as mocked_print:
            with self.assertRaises(Exception) as ctx:
                asyncio.run(ex1.shorter_task())
            self.assertEqual(str(ctx.exception), "Some exception happened!")
            mocked_print.assert_called_once_with("Executing the task to raise an exception!")
            mock_sleep.assert_called_once_with(0.1)

    @patch('asyncio.sleep', return_value=None)
    def test_longer_task(self, mock_sleep):
        """Test longer task function."""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex1.longer_task())
            mocked_print.assert_any_call("Executing the task which will complete!")
            mock_sleep.assert_called_once_with(1)
            mocked_print.assert_any_call("longer_task is done!")

    @patch('asyncio.sleep', return_value=None)
    def test_main(self, mock_sleep):
        """Test main function."""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex1.main())
            mocked_print.assert_any_call("Main coroutine started!")
            mocked_print.assert_any_call("Executing the task to raise an exception!")
            mocked_print.assert_any_call("Executing the task which will complete!")
            mock_sleep.assert_any_call(1)
            mock_sleep.assert_any_call(0.1)
            mocked_print.assert_any_call("longer_task is done!")
            mocked_print.assert_any_call("Exception: Some exception happened!")
            mocked_print.assert_any_call("Main coroutine done!")


class TestEx2ExceptionHandler(unittest.TestCase):
    @patch('asyncio.sleep', return_value=None)
    def test_shorter_task(self, mock_sleep):
        """Test shorter task function."""
        with patch('builtins.print') as mocked_print:
            with self.assertRaises(Exception) as ctx:
                asyncio.run(ex2.shorter_task())
            self.assertEqual(str(ctx.exception), "Some exception happened!")
            mocked_print.assert_called_once_with("Executing the task to raise an exception!")
            mock_sleep.assert_called_once_with(0.01)

    @patch('asyncio.sleep', return_value=None)
    def test_longer_task(self, mock_sleep):
        """Test longer task function."""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex2.longer_task())
            mocked_print.assert_any_call("Executing the task which will complete!")
            mock_sleep.assert_called_once_with(1)
            mocked_print.assert_any_call("longer_task is done!")

    def test_exception_handler(self):
        """Test exception handler."""
        with patch('builtins.print') as mocked_print:
            context = {"exception": "Test exception!"}
            ex2.exception_handler(None, context)
            mocked_print.assert_called_once_with("Exception: Test exception!")

    @patch('asyncio.sleep', return_value=None)
    def test_main(self, mock_sleep):
        """Test main function."""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex2.main())
            mocked_print.assert_any_call("Main coroutine started!")
            mocked_print.assert_any_call("Executing the task to raise an exception!")
            mocked_print.assert_any_call("Executing the task which will complete!")
            mock_sleep.assert_any_call(1)
            mock_sleep.assert_any_call(0.01)
            mocked_print.assert_any_call("longer_task is done!")
            mocked_print.assert_any_call("Exception: Some exception happened!")
            mocked_print.assert_any_call("Main coroutine done!")


class TestEx3CancelTask(unittest.TestCase):
    def test_cancel_me(self):
        """Test cancel_me function."""
        async def run():
            task = asyncio.create_task(ex3.cancel_me())
            task.cancel()
            with self.assertRaises(asyncio.CancelledError):
                await task

        asyncio.run(run())

    @patch('asyncio.sleep', return_value=None)
    def test_main(self, mock_sleep):
        """Test main function"""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex3.main())
            mocked_print.assert_called_once_with("main(): cancel_me is cancelled now")
            mock_sleep.assert_any_call(0.01)


class TestEx4ChainTasks(unittest.IsolatedAsyncioTestCase):
    @patch('asyncio.sleep', return_value=None)
    async def test_task1(self, mock_sleep):
        """Test task1 function."""
        with patch('builtins.print') as mocked_print:
            result = await ex4.task1()
            mock_sleep.assert_called_once_with(1)
            mocked_print.assert_called_once_with(">task1()")
            self.assertEqual(result, 1)

    @patch('asyncio.sleep', return_value=None)
    async def test_task2(self, mock_sleep):
        """Test task2 function."""
        with patch('builtins.print') as mocked_print:
            value = 1
            await ex4.task2(value)
            mock_sleep.assert_called_once_with(1)
            mocked_print.assert_called_once_with(f">task2() got {value}")

    @patch('asyncio.sleep', return_value=None)
    def test_main(self, mock_sleep):
        """Test main function"""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex4.main())
            mocked_print.assert_any_call(">task1()")
            mocked_print.assert_any_call(f">task2() got 1")

            mocked_print.assert_any_call("Main: chain is done")
            mock_sleep.assert_any_call(1)
            self.assertTrue(ex4.event.is_set())


class TestEx5ProducerConsumer(unittest.TestCase):
    @patch('asyncio.sleep', return_value=None)
    def test_producer(self, mock_sleep):
        """Test producer function"""
        channel = asyncio.Queue()
        asyncio.run(ex5.producer(channel))
        self.assertEqual(channel.qsize(), 5)
        mock_sleep.assert_any_call(1)

    @patch('asyncio.sleep', return_value=None)
    def test_main(self, mock_sleep):
        """Test main function"""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex5.main())
            printed = [call.args[0] for call in mocked_print.call_args_list]
            self.assertEqual(
                printed,
                [f"Got number {num}" for num in range(5)] + ["Done!"],
            )
            mock_sleep.assert_any_call(1)


class TestEx6Future(unittest.TestCase):
    def test_main(self):
        """Test main function"""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex6.main())
            mocked_print.assert_any_call("future status is done: False")
            mocked_print.assert_any_call("future status is done: True, future result: 10")
            mocked_print.assert_any_call("future result after being awaited: 10")


if __name__ == '__main__':
    unittest.main()
