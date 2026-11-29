using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class Lumos : MonoBehaviour
{
	public enum service
	{
		SystemInfo,
		Logs,
		Events,
		Feedback,
		Realtime
	}

	private delegate void MessageLogger(object message);

	public const string version = "0.9.1";

	private static string _playerId;

	private static uint _timerInterval = 30u;

	private static bool timerPaused;

	private static List<service> _servicesAvailable = new List<service>();

	public string secretKey;

	public bool runInEditor;

	public bool recordPresetEvents;

	public bool recordErrors;

	public bool recordWarnings;

	public bool recordLogs;

	public static Lumos instance { get; private set; }

	public static bool debug { get; set; }

	public static string appId { get; private set; }

	public static string playerId
	{
		get
		{
			if (_playerId == null)
			{
				_playerId = PlayerPrefs.GetString(LumosUtil.playerIdPrefsKey);
			}
			return _playerId;
		}
		private set
		{
			_playerId = value;
			PlayerPrefs.SetString(LumosUtil.playerIdPrefsKey, value);
		}
	}

	public static bool hasPlayer => PlayerPrefs.HasKey(LumosUtil.playerIdPrefsKey);

	public static uint timerInterval
	{
		get
		{
			return _timerInterval;
		}
		set
		{
			_timerInterval = value;
		}
	}

	public static List<service> servicesAvailable
	{
		get
		{
			return _servicesAvailable;
		}
		set
		{
			_servicesAvailable = value;
		}
	}

	private Lumos()
	{
	}

	private void Awake()
	{
		if (instance != null)
		{
			Log("Destroying duplicate game object instance.");
			Object.Destroy(base.gameObject);
			return;
		}
		instance = this;
		Object.DontDestroyOnLoad(this);
		appId = secretKey.Split('-')[0];
		if (appId == null || appId == string.Empty)
		{
			Remove("Secret key not set.");
			return;
		}
		if (recordPresetEvents)
		{
			base.gameObject.AddComponent<LumosEvents>();
		}
		Application.RegisterLogCallback(LumosLogs.Record);
	}

	private void Start()
	{
		if (hasPlayer)
		{
			Log("Using existing player " + playerId);
			LumosApp.Ping();
		}
		else
		{
			playerId = LumosUtil.GeneratePlayerId();
			Log("Using new player " + playerId);
			LumosApp.Ping(sendPlayerInfo: true);
		}
		RunRoutine(SendQueuedRoutine());
	}

	private void OnGUI()
	{
		LumosFeedback.OnGUI();
	}

	private void OnLevelWasLoaded()
	{
		SendQueued();
	}

	public void SendQueued()
	{
		LumosLogs.Send();
		LumosEvents.Send();
	}

	private IEnumerator SendQueuedRoutine()
	{
		yield return new WaitForSeconds(timerInterval);
		if (!timerPaused)
		{
			SendQueued();
		}
		RunRoutine(SendQueuedRoutine());
	}

	public static void PauseTimer()
	{
		timerPaused = true;
	}

	public static void ResumeTimer()
	{
		timerPaused = false;
	}

	public static Coroutine RunRoutine(IEnumerator routine)
	{
		if (instance == null)
		{
			LogError("Lumos game object must be instantiated before its methods can be called.");
			return null;
		}
		return instance.StartCoroutine(routine);
	}

	public static void Remove(string reason)
	{
		if (instance != null)
		{
			Debug.LogWarning("[Lumos] " + reason + " No information will be recorded.");
			Object.Destroy(instance.gameObject);
		}
	}

	public static void Log(object message)
	{
		LogMessage(Debug.Log, message);
	}

	public static void LogWarning(object message)
	{
		LogMessage(Debug.LogWarning, message);
	}

	public static void LogError(object message)
	{
		LogMessage(Debug.LogError, message);
	}

	private static void LogMessage(MessageLogger logger, object message)
	{
		if (!(instance == null) && debug)
		{
			logger("[Lumos] " + message);
		}
	}

	public static void Event(string name)
	{
		LumosEvents.Record(name, null, repeatable: true);
	}

	public static void Event(string name, int value)
	{
		LumosEvents.Record(name, value, repeatable: true);
	}

	public static void Event(string name, float value)
	{
		LumosEvents.Record(name, value, repeatable: true);
	}

	public static void Event(string name, bool repeatable)
	{
		LumosEvents.Record(name, null, repeatable);
	}

	public static void Event(string name, int value, bool repeatable)
	{
		LumosEvents.Record(name, value, repeatable);
	}

	public static void Event(string name, float value, bool repeatable)
	{
		LumosEvents.Record(name, value, repeatable);
	}

	public static void Feedback(string message)
	{
		LumosFeedback.Record(message, null, null);
	}

	public static void Feedback(string message, string email)
	{
		LumosFeedback.Record(message, email, null);
	}

	public static void Feedback(string message, string email, string type)
	{
		LumosFeedback.Record(message, email, type);
	}

	public static void Realtime(params string[] message)
	{
		LumosRealtime.Record(message);
	}
}
