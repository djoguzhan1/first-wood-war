using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class InGameSubmenu : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024apply_00241532 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal int _0024i_00241533;

			internal Window _0024win_00241534;

			internal UITweener _0024j_00241535;

			internal int _0024_0024428_00241536;

			internal Component[] _0024_0024429_00241537;

			internal int _0024_0024430_00241538;

			internal InGameSubmenu _0024self__00241539;

			public _0024(InGameSubmenu self_)
			{
				_0024self__00241539 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024i_00241533 = 0;
					if (!_0024self__00241539.shown && _0024self__00241539.playPause)
					{
						if ((bool)CameraEffect.current)
						{
							_0024self__00241539.StartCoroutine_Auto(CameraEffect.current.play(CameraEffectList.SmoothGrayscale, _0024self__00241539.delayTime, 0f, 1f + PlayerPrefsExt.GetFloat("Application.prefs.contrast", 0f)));
						}
						App.playGame();
						App.playerMain.OnPlayGame();
					}
					if (!RuntimeServices.EqualityOperator(_0024self__00241539.items, null))
					{
						_0024win_00241534 = null;
						for (_0024i_00241533 = 0; _0024i_00241533 < _0024self__00241539.items.Length; _0024i_00241533++)
						{
							if (!(_0024self__00241539.items[_0024i_00241533] == null))
							{
								_0024win_00241534 = ((Window)_0024self__00241539.items[_0024i_00241533].GetComponent(typeof(Window))) as Window;
								if (_0024win_00241534 != null)
								{
									_0024win_00241534.setBackgroundInactive();
									if (_0024self__00241539.shown)
									{
										_0024win_00241534.showBackground();
										_0024win_00241534.show();
									}
									else
									{
										_0024win_00241534.hideBackground();
										_0024win_00241534.hide();
									}
								}
								_0024_0024428_00241536 = 0;
								_0024_0024429_00241537 = _0024self__00241539.items[_0024i_00241533].GetComponents(typeof(UITweener));
								for (_0024_0024430_00241538 = _0024_0024429_00241537.Length; _0024_0024428_00241536 < _0024_0024430_00241538; _0024_0024428_00241536++)
								{
									if (_0024self__00241539.playPause)
									{
										if (((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) is TweenPosition || ((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) is TweenRotation || ((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) is TweenScale)
										{
											((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]).Play(_0024self__00241539.shown);
										}
									}
									else
									{
										if (((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) is TweenColor)
										{
											(((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) as TweenColor).color = Color.white;
										}
										if (_0024i_00241533 == 0)
										{
											if (((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) is TweenRotation)
											{
												((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]).Play(_0024self__00241539.shown);
											}
										}
										else if (((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) is TweenPosition || ((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) is TweenRotation || ((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]) is TweenScale)
										{
											((UITweener)_0024_0024429_00241537[_0024_0024428_00241536]).Play(_0024self__00241539.shown);
										}
									}
								}
							}
						}
					}
					if (_0024self__00241539.playPause && _0024self__00241539.items[0] != null)
					{
						(((UISprite)_0024self__00241539.items[0].GetComponent(typeof(UISprite))) as UISprite).spriteName = ((!_0024self__00241539.shown) ? "pause" : "play");
					}
					if (_0024self__00241539.shown && _0024self__00241539.playPause)
					{
						if ((bool)CameraEffect.current)
						{
							_0024self__00241539.StartCoroutine_Auto(CameraEffect.current.play(CameraEffectList.SmoothGrayscale, _0024self__00241539.delayTime, 1f + PlayerPrefsExt.GetFloat("Application.prefs.contrast", 0f), 0f));
						}
						App.pauseGame();
						App.playerMain.OnPauseGame();
					}
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					_0024self__00241539.completed = true;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal InGameSubmenu _0024self__00241540;

		public _0024apply_00241532(InGameSubmenu self_)
		{
			_0024self__00241540 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241540);
		}
	}

	public float delayTime;

	public float timeToShow;

	public GameObject[] items;

	public float[] delays;

	public float[] delaysOut;

	private bool shown;

	private bool completed;

	public bool playPause;

	[NonSerialized]
	public static InGameSubmenu submenu;

	private bool isLoaded;

	public InGameSubmenu()
	{
		completed = true;
		playPause = true;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLateLoad += OnLateLoad;
		GlobalEventsExt.OnLoadBegin += OnLoadBegin;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
		GlobalEventsExt.OnLoadBegin -= OnLoadBegin;
	}

	public virtual void Start()
	{
		if (playPause)
		{
			submenu = this;
		}
	}

	public virtual void OnApplicationPause(bool pause)
	{
		if (playPause && !App.noPauseMenu && !pause && isLoaded && !(App.mainCameraMovement == null) && App.mainCameraMovement.endedView && !App.isPaused())
		{
			show();
		}
	}

	public virtual void Update()
	{
		if (Input.GetKeyUp(KeyCode.Escape))
		{
			if (shown)
			{
				App.Quit();
			}
			else
			{
				show();
			}
		}
	}

	public virtual bool isShown()
	{
		return shown;
	}

	public virtual void showHide(GameObject obj)
	{
		if (shown)
		{
			hide();
		}
		else
		{
			show();
		}
	}

	public virtual void hide()
	{
		if (!shown)
		{
			return;
		}
		shown = false;
		if (!completed)
		{
			return;
		}
		completed = false;
		if (!(App.mainCameraMovement == null) && App.mainCameraMovement.endedView)
		{
			if (playPause)
			{
				App.restoreViewAuto();
			}
			StartCoroutine_Auto(apply());
		}
	}

	public virtual void show()
	{
		if (shown)
		{
			return;
		}
		shown = true;
		if (!completed)
		{
			return;
		}
		completed = false;
		if (!(App.mainCameraMovement == null) && App.mainCameraMovement.endedView)
		{
			if (playPause)
			{
				App.gameMenuView();
			}
			StartCoroutine_Auto(apply());
		}
	}

	public virtual void OnLoadBegin()
	{
		isLoaded = true;
	}

	public virtual void OnLateLoad()
	{
		if ((bool)CameraEffect.current)
		{
			StartCoroutine_Auto(CameraEffect.current.play(CameraEffectList.SmoothGrayscale, delayTime, 0f, 1f + PlayerPrefsExt.GetFloat("Application.prefs.contrast", 0f)));
		}
	}

	private IEnumerator apply()
	{
		return new _0024apply_00241532(this).GetEnumerator();
	}
}
