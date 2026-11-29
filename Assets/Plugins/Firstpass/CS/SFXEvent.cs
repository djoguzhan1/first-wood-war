public class SFXEvent : SFXEventBehaviour
{
	public Events onEvent;

	public Style playStyle;

	public SoundList[] playSounds;

	public void Awake()
	{
		Init(playSounds);
	}

	public void Start()
	{
		if (onEvent == Events.OnStart)
		{
			Play();
		}
	}

	public void OnManual()
	{
		if (onEvent == Events.ManualEvent)
		{
			Play();
		}
	}

	public void OnEnable()
	{
		if (!(SFXMain.instance == null) && SFXMain.instance.inGame() && onEvent == Events.OnEnable)
		{
			Play();
		}
	}

	public void OnDisable()
	{
		if (!(SFXMain.instance == null) && SFXMain.instance.inGame() && onEvent == Events.OnDisable)
		{
			Play();
		}
	}

	public void OnClick()
	{
		if (onEvent == Events.OnClick)
		{
			Play();
		}
	}

	public void Play()
	{
		PlaySound(playSounds, playStyle);
	}

	public void Play(SoundList.SoundFiles soundFile)
	{
		if (onEvent == Events.ManualEvent)
		{
			PlaySound(playSounds[0], soundFile, playStyle);
		}
	}
}
