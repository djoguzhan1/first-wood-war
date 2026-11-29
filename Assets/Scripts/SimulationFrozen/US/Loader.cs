using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class Loader : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024hideStaticLoaderYield_00242188 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal GameObject _0024_go_00242189;

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					Transition.play(TransitionStyle.Fade, 5f, autoDestruct: true);
					result = (Yield(3, new WaitForSeconds(2.5f)) ? 1 : 0);
					break;
				case 3:
					_0024_go_00242189 = GameObject.Find("/StaticLoader") as GameObject;
					if (_0024_go_00242189 != null)
					{
						go.SetActive(value: false);
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024startLoad_00242190 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal AsyncOperation _0024async_00242191;

			internal int _0024level_00242192;

			internal Loader _0024self__00242193;

			public _0024(int level, Loader self_)
			{
				_0024level_00242192 = level;
				_0024self__00242193 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00242193.levelSprite.material = null;
					_0024self__00242193.levelSprite.material = new Material(Shader.Find("Unlit/Transparent Colored") as Shader);
					_0024self__00242193.levelSprite.material.mainTexture = Resources.Load("Data/Interface/MapsImages/" + _0024level_00242192) as Texture;
					_0024self__00242193.levelSprite.color = Color.white;
					NetworkSolutionMain.Reset();
					NetworkSolutionMain.ResetBuffer();
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					Garbage.PreloadScene();
					result = (Yield(3, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 3:
					Garbage.Collect();
					result = (YieldDefault(4) ? 1 : 0);
					break;
				case 4:
					_0024async_00242191 = null;
					Application.backgroundLoadingPriority = ThreadPriority.Low;
					_0024async_00242191 = Application.LoadLevelAsync("map" + _0024level_00242192);
					goto case 5;
				case 5:
					result = ((_0024async_00242191.isDone ? YieldDefault(6) : Yield(5, new WaitForSeconds(0.3f))) ? 1 : 0);
					break;
				case 6:
					Application.backgroundLoadingPriority = ThreadPriority.Low;
					_0024async_00242191 = Application.LoadLevelAdditiveAsync("mapPreloader");
					goto case 7;
				case 7:
					if (!_0024async_00242191.isDone)
					{
						result = (Yield(7, new WaitForSeconds(0.3f)) ? 1 : 0);
						break;
					}
					goto case 8;
				case 8:
					if (Players._players == null)
					{
						result = (YieldDefault(8) ? 1 : 0);
						break;
					}
					goto case 9;
				case 9:
					result = ((Players._players.inited ? Yield(10, new WaitForSeconds(1f)) : YieldDefault(9)) ? 1 : 0);
					break;
				case 10:
					MainLoader.sendStatus(App.playerId, SendStatus.Ready);
					Transition.play(TransitionStyle.Fade, 4f, autoDestruct: true);
					result = (Yield(11, new WaitForSeconds(2f)) ? 1 : 0);
					break;
				case 11:
					Time.timeScale = 1f;
					App.onLoadBegin(_0024level_00242192, 2f);
					if (_0024self__00242193.trMainLoader != null)
					{
						UnityEngine.Object.Destroy(_0024self__00242193.trMainLoader.gameObject);
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024level_00242194;

		internal Loader _0024self__00242195;

		public _0024startLoad_00242190(int level, Loader self_)
		{
			_0024level_00242194 = level;
			_0024self__00242195 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024level_00242194, _0024self__00242195);
		}
	}

	public bool onLevelLoad;

	[NonSerialized]
	public static Loader _loader;

	private AsyncOperation async;

	private int loadingLevel;

	[NonSerialized]
	private static int steps;

	[NonSerialized]
	private static float currentStep;

	[NonSerialized]
	private static GameObject go;

	public Transform trMainLoader;

	public UITexture levelSprite;

	private UISpriteAnimation uiSpriteAnimation;

	private UISprite uiSpriteLoading;

	public Loader()
	{
		onLevelLoad = true;
	}

	public static void updateValue()
	{
		if (!(go != null))
		{
			return;
		}
		UISlider uISlider = ((UISlider)go.GetComponentInChildren(typeof(UISlider))) as UISlider;
		if ((bool)uISlider)
		{
			if (steps == 0)
			{
				steps = 1;
			}
			uISlider.sliderValue = currentStep / (float)steps;
		}
	}

	public static void addProgressValue()
	{
		currentStep += 1f;
		updateValue();
	}

	public static void setProgressSteps(int steps)
	{
		Loader.steps = steps;
		currentStep = 0f;
		updateValue();
	}

	public static void showStaticLoader()
	{
		if (go != null)
		{
			go.SetActive(value: true);
			SFXPlayer.StopMusic();
			Garbage.PreloadScene();
		}
	}

	public virtual IEnumerator hideStaticLoaderYield()
	{
		return new _0024hideStaticLoaderYield_00242188().GetEnumerator();
	}

	public static void hideStaticLoaderGO()
	{
		MainLoader.setLoadPrefs();
		GameObject gameObject = GameObject.Find("/StaticLoader") as GameObject;
		if (gameObject != null)
		{
			gameObject.SetActive(value: false);
		}
	}

	public static void hideStaticLoader()
	{
		MainLoader.setLoadPrefs();
		if (_loader != null)
		{
			_loader.StartCoroutine(_loader.hideStaticLoaderYield());
		}
	}

	public static void hideLevelLoader()
	{
		UnityEngine.Object.Destroy(GameObject.Find("/Loader") as GameObject);
	}

	public virtual void init()
	{
		_loader = this;
	}

	public virtual void Start()
	{
		if (go == null)
		{
			go = GameObject.Find("/StaticLoader");
		}
		if (onLevelLoad)
		{
			init();
			SFXPlayer.StopMusic();
			UnityEngine.Object.DontDestroyOnLoad(this);
			loadLevel();
		}
	}

	private void loadLevel()
	{
		loadingLevel = PlayerPrefsExt.GetInt("Level", 0);
		TipItem tip = Tips.getTip();
		tip.publish();
		if (isLevelOpen(loadingLevel))
		{
			PlayerPrefsExt.SetInt("Level", 0);
			PlayerPrefsExt.SetInt("LastLevel", loadingLevel);
			int num = PlayerPrefsExt.GetInt("LevelMulti", 0);
			if (num == 1)
			{
				Network.maxConnections = 2;
				NetworkSolutionView.onlineMode = true;
				if (NetworkSolutionReference.multiplayerMode == MultiplayerMode.GameCenter)
				{
					StartCoroutine_Auto(startLoad(loadingLevel));
				}
			}
			else
			{
				NetworkSolutionView.onlineMode = false;
				StartCoroutine_Auto(startLoad(loadingLevel));
			}
		}
		else
		{
			Debug.LogError("start menu");
			LoadMenu.startMenu();
			UnityEngine.Object.Destroy(gameObject);
		}
	}

	private IEnumerator startLoad(int level)
	{
		return new _0024startLoad_00242190(level, this).GetEnumerator();
	}

	private bool isLevelOpen(int level)
	{
		return level > 0;
	}
}
