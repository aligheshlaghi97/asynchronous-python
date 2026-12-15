import asyncio
import os
import sys
import unittest
from unittest.mock import patch

sys.path.append(os.path.abspath('docs/6. Exploring Features of New Python Versions'))
import ex_6_1 as ex1
import ex_6_2 as ex2
import ex_6_3 as ex3


class TestCallGraph(unittest.TestCase):
    def test_print_call_graph_shows_parent(self):
        """print_call_graph shows the suspended task and the task awaiting it."""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex1.main())
        output = mocked_print.call_args[0][0]
        self.assertIn("name='Levitate'", output)
        self.assertIn('async play()', output)
        self.assertIn('Awaited by:', output)
        self.assertIn('async main()', output)


class TestTaskGroupCancel(unittest.TestCase):
    def test_cancel_stops_workers_and_exits_group(self):
        """TaskGroup.cancel stops the workers and the group exits."""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex2.main())
        printed = [call[0][0] for call in mocked_print.call_args_list]
        self.assertEqual(printed[0], 'goal reached')
        self.assertIn('one cancelled', printed)
        self.assertIn('two cancelled', printed)
        self.assertEqual(printed[-1], 'task group exited')
        self.assertNotIn('one finished', printed)
        self.assertNotIn('two finished', printed)


class TestEventLoopSetup(unittest.TestCase):
    def test_get_event_loop_without_a_loop(self):
        """get_event_loop raises when the thread has no current loop."""
        with patch('builtins.print') as mocked_print:
            ex3.show_no_running_loop()
        printed = [call[0][0] for call in mocked_print.call_args_list]
        self.assertEqual(printed[0], 'RuntimeError')
        self.assertEqual(
            str(printed[1]),
            "There is no current event loop in thread 'MainThread'.",
        )

    def test_running_loop_and_iscoroutinefunction(self):
        """loop_factory selects the loop, and inspect checks coroutine functions."""
        with patch('builtins.print') as mocked_print:
            asyncio.run(ex3.main(), loop_factory=asyncio.SelectorEventLoop)
        printed = [call[0][0] for call in mocked_print.call_args_list]
        self.assertEqual(printed, [True, True, False])


if __name__ == '__main__':
    unittest.main()
