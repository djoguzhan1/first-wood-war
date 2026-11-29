using UnityEngine;

public class SFXMain : MonoBehaviourExt
{
	public AudioListener menu;

	public AudioListener game;

	public AudioSource gameSource;

	public static SFXMain instance;

	public bool inGame()
	{
		if (menu.enabled)
		{
			return false;
		}
		return true;
	}

	public void OnEnable()
	{
		GlobalEventsExt.OnLoad += OnLoad;
		GlobalEventsExt.OnLoadMenu += OnLoadMenu;
	}

	public void OnDisable()
	{
		GlobalEventsExt.OnLoad -= OnLoad;
		GlobalEventsExt.OnLoadMenu -= OnLoadMenu;
	}

	public void OnLoad()
	{
		if (!(Camera.main == null))
		{
			game = Camera.main.GetComponent<AudioListener>();
			if (!(game == null))
			{
				menu.enabled = false;
				game.enabled = true;
			}
		}
	}

	public void OnLoadMenu()
	{
		if (game != null)
		{
			game.enabled = false;
		}
		menu.enabled = true;
	}

	public void Start()
	{
		instance = this;
		menu.enabled = true;
		if (game != null)
		{
			game.enabled = false;
		}
	}

	public void Play(AudioClip clip, float volume, bool loop)
	{
		gameSource.volume = volume / 4f;
		gameSource.loop = loop;
		gameSource.PlayOneShot(clip);
	}
}
