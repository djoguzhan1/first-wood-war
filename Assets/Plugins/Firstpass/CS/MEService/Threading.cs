using System;
using System.Collections.Generic;
using System.Threading;
namespace MEService
{
	public class Threading : MonoBehaviourExt
	{
		public abstract class TaskBase
		{
			public enum State
			{
				Idle,
				Working,
				Completed
			}

			public State state;

			public bool completed => state == State.Completed;

			public void Do()
			{
				if (!completed)
				{
					state = State.Working;
					InternalDo();
					state = State.Completed;
				}
			}

			public abstract void InternalDo();

			public abstract void OnCompleted();
		}

		public class Task<T> : TaskBase
		{
			private Func<T> function;

			private Action<T> callback;

			private T result;

			public Task(Func<T> function, Action<T> callback)
			{
				state = State.Idle;
				this.callback = callback;
				this.function = function;
			}

			public override void OnCompleted()
			{
				if (callback != null)
				{
					callback(result);
				}
			}

			public override void InternalDo()
			{
				result = function();
			}

			public TResult GetResult<TResult>()
			{
				return (TResult)(object)Result();
			}

			public T Result()
			{
				return (T)(object)result;
			}
		}

		public static Threading instance;

		private Thread netThread;

		private List<TaskBase> taskList;

		private int frameRate = 30;

		private void Start()
		{
			if (!(instance != null))
			{
				instance = this;
				frameRate = 200;
				taskList = new List<TaskBase>();
				netThread = new Thread(threadLoop);
				netThread.Start();
			}
		}

		private void Update()
		{
			if (taskList.Count <= 0)
			{
				return;
			}
			int i = 0;
			for (int num = taskList.Count; i < num && i >= 0; i++)
			{
				if (taskList[i] != null && taskList[i].completed)
				{
					taskList[i].OnCompleted();
					taskList.RemoveAt(i);
					num--;
					i--;
				}
			}
		}

		private void OnApplicationQuit()
		{
			if (netThread != null)
			{
				netThread.Abort();
			}
		}

		private void threadLoop()
		{
			while (true)
			{
				invokeTasks();
				Thread.Sleep(frameRate);
			}
		}

		private void invokeTasks()
		{
			try
			{
				if (taskList.Count <= 0)
				{
					return;
				}
				int i = 0;
				for (int count = taskList.Count; i < count; i++)
				{
					if (taskList[i] != null && !taskList[i].completed)
					{
						taskList[i].Do();
					}
				}
			}
			catch (Exception)
			{
			}
		}

		public static void AddTask<T>(Func<T> function, Action<T> callback)
		{
			lock (instance.taskList)
			{
				instance.taskList.Add(new Task<T>(function, callback));
			}
		}
	}
}
