using UnityEngine;

public class NetworkSolutionVoice : MonoBehaviourExt
{
	private bool microphoneEnabled;

	private bool voiceEnabled;

	public UIWidget buttonVoiceChat;

	public UIWidget buttonMicrophone;

	public UIFilledSprite buttonVoiceChatHighlight;

	public UIFilledSprite buttonMicrophoneHighlight;

	private float buttonVoiceChatHighlightNeed;

	private float buttonMicrophoneHighlightNeed;

	public WindowExt win;

	public WindowExt waitingWin;

	public static NetworkSolutionVoice instance;

	public void Awake()
	{
		instance = this;
	}

	public void OnEnable()
	{
	}

	public void OnDisable()
	{
	}

	public void playerBeganSpeaking(string playerId)
	{
		if (playerId == NetworkSolutionMatching.otherPlayerId)
		{
			buttonVoiceChatHighlightNeed = 1f;
		}
	}

	public void playerStoppedSpeaking(string playerId)
	{
		if (playerId == NetworkSolutionMatching.otherPlayerId)
		{
			buttonVoiceChatHighlightNeed = 0f;
		}
	}

	public void OnShow()
	{
		OnHide();
		microphoneEnabled = ((PlayerPrefs.GetInt("Multiplayer.microphone.enabled", 0) != 0) ? true : false);
		voiceEnabled = ((PlayerPrefs.GetInt("Multiplayer.voice.enabled", 0) != 0) ? true : false);
		applyProperties();
	}

	public void OnHide()
	{
		microphoneEnabled = false;
		voiceEnabled = false;
		applyProperties();
	}

	public void applyProperties()
	{
		if (!microphoneEnabled)
		{
			buttonMicrophone.color = NetworkSolutionMatching.disabledColor;
			buttonMicrophoneHighlight.color = NetworkSolutionMatching.disabledColor;
			PlayerPrefs.SetInt("Multiplayer.microphone.enabled", 0);
			buttonMicrophoneHighlightNeed = 0f;
		}
		else
		{
			buttonMicrophone.color = NetworkSolutionMatching.enabledColor;
			buttonMicrophoneHighlight.color = NetworkSolutionMatching.enabledColor;
			PlayerPrefs.SetInt("Multiplayer.microphone.enabled", 1);
			buttonMicrophoneHighlightNeed = 1f;
		}
		if (!voiceEnabled)
		{
			buttonVoiceChat.color = NetworkSolutionMatching.disabledColor;
			buttonVoiceChatHighlight.color = NetworkSolutionMatching.disabledColor;
			PlayerPrefs.SetInt("Multiplayer.voice.enabled", 0);
		}
		else
		{
			buttonVoiceChat.color = NetworkSolutionMatching.enabledColor;
			buttonVoiceChatHighlight.color = NetworkSolutionMatching.enabledColor;
			PlayerPrefs.SetInt("Multiplayer.voice.enabled", 1);
		}
	}

	public void ToggleMicrophone()
	{
		microphoneEnabled = !microphoneEnabled;
		applyProperties();
	}

	public void ToggleVoice()
	{
		voiceEnabled = !voiceEnabled;
		applyProperties();
	}
}
