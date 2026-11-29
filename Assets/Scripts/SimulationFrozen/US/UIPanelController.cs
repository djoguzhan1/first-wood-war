using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class UIPanelController : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024SetActive_00241905 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal bool _0024heroShow_00241906;

			internal UITweener _0024uit_00241907;

			internal UIPanelControllerAnchor _0024uia_00241908;

			internal AchievementPanel _0024achPanel_00241909;

			internal int _0024_0024724_00241910;

			internal Component[] _0024_0024725_00241911;

			internal int _0024_0024726_00241912;

			internal int _0024_0024728_00241913;

			internal Component[] _0024_0024729_00241914;

			internal int _0024_0024730_00241915;

			internal IEnumerator _0024_0024iterator_00241171_00241916;

			internal IEnumerator _0024_0024iterator_00241172_00241917;

			internal UIPanelController _0024self__00241918;

			public _0024(UIPanelController self_)
			{
				_0024self__00241918 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024heroShow_00241906 = false;
					if (_0024self__00241918.heroWindows != null && _0024self__00241918.heroWindows.setActive())
					{
						_0024heroShow_00241906 = true;
					}
					_0024self__00241918.mainObject.SetActive(value: true);
					if (_0024self__00241918.upgradesMain != null)
					{
						_0024self__00241918.StartCoroutine_Auto(_0024self__00241918.upgradesMain.OnShow(_0024heroShow_00241906, ((HeroWindow)_0024self__00241918.heroWindows.window.GetComponent(typeof(HeroWindow))) as HeroWindow));
						result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
						break;
					}
					if (_0024self__00241918.withBackground)
					{
						TweenPosition.Begin(_0024self__00241918.backUI, 0.5f, Vector3.zero);
					}
					else
					{
						TweenPosition.Begin(_0024self__00241918.backUI, 0.5f, new Vector3(0f, ScreenExt.height, 0f));
					}
					_0024uit_00241907 = null;
					if (_0024self__00241918.includeChildren)
					{
						_0024_0024iterator_00241171_00241916 = _0024self__00241918.GetComponentsInChildren(typeof(UITweener), includeInactive: true).GetEnumerator();
						while (_0024_0024iterator_00241171_00241916.MoveNext())
						{
							object obj = _0024_0024iterator_00241171_00241916.Current;
							if (!(obj is UITweener))
							{
								obj = RuntimeServices.Coerce(obj, typeof(UITweener));
							}
							_0024uit_00241907 = (UITweener)obj;
							_0024uit_00241907.Play(forward: true);
						}
					}
					else
					{
						_0024_0024iterator_00241172_00241917 = _0024self__00241918.GetComponents(typeof(UITweener)).GetEnumerator();
						while (_0024_0024iterator_00241172_00241917.MoveNext())
						{
							object obj2 = _0024_0024iterator_00241172_00241917.Current;
							if (!(obj2 is UITweener))
							{
								obj2 = RuntimeServices.Coerce(obj2, typeof(UITweener));
							}
							_0024uit_00241907 = (UITweener)obj2;
							_0024uit_00241907.Play(forward: true);
						}
					}
					result = (Yield(3, new WaitForSeconds(_0024self__00241918.timeToShow)) ? 1 : 0);
					break;
				case 2:
					TweenPosition.Begin(_0024self__00241918.backUI, 0.5f, new Vector3(0f, ScreenExt.height, 0f));
					goto case 1;
				case 3:
					_0024_0024724_00241910 = 0;
					_0024_0024725_00241911 = _0024self__00241918.GetComponentsInChildren(typeof(UIPanelControllerAnchor), includeInactive: true);
					for (_0024_0024726_00241912 = _0024_0024725_00241911.Length; _0024_0024724_00241910 < _0024_0024726_00241912; _0024_0024724_00241910++)
					{
						((UIAnchor)((UIPanelControllerAnchor)_0024_0024725_00241911[_0024_0024724_00241910]).GetComponent(typeof(UIAnchor))).enabled = true;
					}
					_0024_0024728_00241913 = 0;
					_0024_0024729_00241914 = _0024self__00241918.GetComponentsInChildren(typeof(AchievementPanel), includeInactive: true);
					for (_0024_0024730_00241915 = _0024_0024729_00241914.Length; _0024_0024728_00241913 < _0024_0024730_00241915; _0024_0024728_00241913++)
					{
						((AchievementPanel)_0024_0024729_00241914[_0024_0024728_00241913]).OnRefresh();
					}
					GlobalEvents.OnSetKey();
					Garbage.Collect();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UIPanelController _0024self__00241919;

		public _0024SetActive_00241905(UIPanelController self_)
		{
			_0024self__00241919 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241919);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024SetInactive_00241920 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal UIPanelControllerAnchor _0024uia_00241921;

			internal UITweener _0024uit_00241922;

			internal int _0024_0024732_00241923;

			internal Component[] _0024_0024733_00241924;

			internal int _0024_0024734_00241925;

			internal IEnumerator _0024_0024iterator_00241173_00241926;

			internal IEnumerator _0024_0024iterator_00241174_00241927;

			internal UIPanelController _0024self__00241928;

			public _0024(UIPanelController self_)
			{
				_0024self__00241928 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241928.heroWindows != null)
					{
						_0024self__00241928.heroWindows.setInactive();
					}
					if (_0024self__00241928.uiMultiplayerSlider != null)
					{
						_0024self__00241928.uiMultiplayerSlider.OnCloseWin();
					}
					if (_0024self__00241928.upgradesMain != null)
					{
						if (_0024self__00241928.upgradesMain.gameObject.activeInHierarchy)
						{
							_0024self__00241928.StartCoroutine_Auto(_0024self__00241928.upgradesMain.OnHide(new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(_0024self__00241928.setMainInactive))));
						}
						else
						{
							_0024self__00241928.setMainInactive();
						}
						goto case 1;
					}
					_0024_0024732_00241923 = 0;
					_0024_0024733_00241924 = _0024self__00241928.GetComponentsInChildren(typeof(UIPanelControllerAnchor), includeInactive: true);
					for (_0024_0024734_00241925 = _0024_0024733_00241924.Length; _0024_0024732_00241923 < _0024_0024734_00241925; _0024_0024732_00241923++)
					{
						((UIAnchor)((UIPanelControllerAnchor)_0024_0024733_00241924[_0024_0024732_00241923]).GetComponent(typeof(UIAnchor))).enabled = false;
					}
					_0024uit_00241922 = null;
					if (_0024self__00241928.includeChildren)
					{
						_0024_0024iterator_00241173_00241926 = _0024self__00241928.GetComponentsInChildren(typeof(UITweener), includeInactive: true).GetEnumerator();
						while (_0024_0024iterator_00241173_00241926.MoveNext())
						{
							object obj = _0024_0024iterator_00241173_00241926.Current;
							if (!(obj is UITweener))
							{
								obj = RuntimeServices.Coerce(obj, typeof(UITweener));
							}
							_0024uit_00241922 = (UITweener)obj;
							_0024uit_00241922.Play(forward: false);
						}
					}
					else
					{
						_0024_0024iterator_00241174_00241927 = _0024self__00241928.GetComponents(typeof(UITweener)).GetEnumerator();
						while (_0024_0024iterator_00241174_00241927.MoveNext())
						{
							object obj2 = _0024_0024iterator_00241174_00241927.Current;
							if (!(obj2 is UITweener))
							{
								obj2 = RuntimeServices.Coerce(obj2, typeof(UITweener));
							}
							_0024uit_00241922 = (UITweener)obj2;
							_0024uit_00241922.Play(forward: false);
						}
					}
					result = (Yield(2, new WaitForSeconds(_0024self__00241928.timeToHide)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241928.setMainInactive();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal UIPanelController _0024self__00241929;

		public _0024SetInactive_00241920(UIPanelController self_)
		{
			_0024self__00241929 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241929);
		}
	}

	public float timeToHide;

	public float timeToShow;

	public bool includeChildren;

	public GameObject mainObject;

	public UpgradesMain upgradesMain;

	public GameObject backUI;

	public bool withBackground;

	public UIMultiplayerSlider uiMultiplayerSlider;

	private HeroWindows heroWindows;

	public UIPanelController()
	{
		timeToHide = 0.5f;
		timeToShow = 0.5f;
		includeChildren = true;
		withBackground = true;
	}

	public virtual void OnEnable()
	{
		StartCoroutine(SetInactive());
	}

	public virtual void Awake()
	{
		heroWindows = ((HeroWindows)GetComponent(typeof(HeroWindows))) as HeroWindows;
	}

	public virtual IEnumerator SetActive()
	{
		return new _0024SetActive_00241905(this).GetEnumerator();
	}

	private void setMainInactive()
	{
		mainObject.SetActive(value: false);
	}

	public virtual IEnumerator SetInactive()
	{
		return new _0024SetInactive_00241920(this).GetEnumerator();
	}
}
