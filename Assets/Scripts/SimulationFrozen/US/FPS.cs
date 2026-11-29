using System;

[Serializable]
public class FPS : IgnoreTime
{
	[NonSerialized]
	private static FPS instance;

	private bool started;

	private int avgFPS;

	private int currentFPS;

	private float iTimer;

	public static void StartRecord()
	{
		instance.start();
	}

	public static void StopRecord()
	{
		instance.stop();
	}

	public virtual void start()
	{
		avgFPS = 0;
		currentFPS = 0;
		iTimer = 0f;
		resetRealTimeDelta();
		started = true;
	}

	public virtual void stop()
	{
		started = false;
	}

	public static float getValue()
	{
		return (!(instance == null)) ? ((float)instance.avgFPS) : 0f;
	}

	public virtual void Start()
	{
		instance = this;
	}

	public virtual void Update()
	{
		if (started)
		{
			iTimer = realTimeDelta;
			if (!(iTimer < 1f))
			{
				avgFPS = currentFPS;
				currentFPS = 0;
				iTimer = 0f;
				resetRealTimeDelta();
			}
			else
			{
				currentFPS++;
			}
		}
	}
}
