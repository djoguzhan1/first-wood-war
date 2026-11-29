using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class LoadMenu : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024startMenuYield_00241259 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal AsyncOperation _0024async_00241260;

			internal LoadMenu _0024self__00241261;

			public _0024(LoadMenu self_)
			{
				_0024self__00241261 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					NGUIfixer.callback = _0024adaptor_0024__WorkerTree_die_0024callable5_0024122_61___0024Action_00243.Adapt(_0024self__00241261.LoadedMenuCallback);
					App.resetSpeed();
					Loader.showStaticLoader();
					result = (Yield(2, new WaitForSeconds(2f)) ? 1 : 0);
					break;
				case 2:
					Loader.setProgressSteps(6);
					MainLoader.reset();
					Loader.addProgressValue();
					GlobalEventsExt.OnLoadMenuFirstEvent();
					GlobalEventsExt.OnLoadMenuEvent();
					Garbage.PreloadScene();
					result = (YieldDefault(3) ? 1 : 0);
					break;
				case 3:
					Garbage.Collect();
					result = (YieldDefault(4) ? 1 : 0);
					break;
				case 4:
					Loader.addProgressValue();
					Application.backgroundLoadingPriority = ThreadPriority.Low;
					_0024async_00241260 = Application.LoadLevelAdditiveAsync("menu");
					goto case 5;
				case 5:
					if (!_0024async_00241260.isDone)
					{
						result = (YieldDefault(5) ? 1 : 0);
						break;
					}
					Loader.addProgressValue();
					GlobalEventsExt.OnLoadMenuAfterEvent();
					Loader.addProgressValue();
					GlobalEventsExt.OnLoadMenuAfterLastEvent();
					Loader.addProgressValue();
					result = (YieldDefault(6) ? 1 : 0);
					break;
				case 6:
					Transition.@event = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(hideLoaderYield));
					Transition.play(TransitionStyle.Fade, 2f, autoDestruct: true);
					App.Reset();
					Players.Reset();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal LoadMenu _0024self__00241262;

		public _0024startMenuYield_00241259(LoadMenu self_)
		{
			_0024self__00241262 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241262);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024LoadedMenuCallback_00241263 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (firstLoadMenu)
					{
						Loader.addProgressValue();
					}
					GlobalEventsExt.OnLoadMenuAfterEvent();
					if (firstLoadMenu)
					{
						Loader.addProgressValue();
					}
					GlobalEventsExt.OnLoadMenuAfterLastEvent();
					if (firstLoadMenu)
					{
						Loader.addProgressValue();
					}
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					if (firstLoadMenu)
					{
						Transition.@event = new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(hideLoaderYield));
						Transition.play(TransitionStyle.Fade, 2f, autoDestruct: true);
					}
					App.Reset();
					Players.Reset();
					firstLoadMenu = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<object> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024startMenuStaticYield_00241264 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal AsyncOperation _0024async_00241265;

			internal LoadMenu _0024self__00241266;

			public _0024(LoadMenu self_)
			{
				_0024self__00241266 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					NGUIfixer.callback = _0024adaptor_0024__WorkerTree_die_0024callable5_0024122_61___0024Action_00243.Adapt(_0024self__00241266.LoadedMenuCallback);
					GlobalEventsExt.OnLoadMenuFirstEvent();
					GlobalEventsExt.OnLoadMenuEvent();
					Garbage.PreloadScene();
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					Garbage.Collect();
					result = (Yield(3, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 3:
					Application.backgroundLoadingPriority = ThreadPriority.Low;
					_0024async_00241265 = Application.LoadLevelAdditiveAsync("menu");
					goto case 4;
				case 4:
					if (!_0024async_00241265.isDone)
					{
						result = (Yield(4, new WaitForSeconds(0.3f)) ? 1 : 0);
						break;
					}
					GlobalEventsExt.OnLoadMenuAfterEvent();
					GlobalEventsExt.OnLoadMenuAfterLastEvent();
					App.Reset();
					Players.Reset();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal LoadMenu _0024self__00241267;

		public _0024startMenuStaticYield_00241264(LoadMenu self_)
		{
			_0024self__00241267 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024self__00241267);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_loadMenu_00241268 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					startMenu();
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<object> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[NonSerialized]
	public static LoadMenu instance;

	[NonSerialized]
	public static bool firstLoadMenu = true;

	public virtual void Start()
	{
		instance = this;
	}

	public static void startMenu()
	{
		instance.StartCoroutine(instance.startMenuYield());
	}

	public virtual IEnumerator startMenuYield()
	{
		return new _0024startMenuYield_00241259(this).GetEnumerator();
	}

	private IEnumerator LoadedMenuCallback()
	{
		return new _0024LoadedMenuCallback_00241263().GetEnumerator();
	}

	public virtual IEnumerator startMenuStaticYield()
	{
		return new _0024startMenuStaticYield_00241264(this).GetEnumerator();
	}

	public static void hideLoaderYield()
	{
		Loader.hideStaticLoaderGO();
	}

	public virtual void loadMenu()
	{
		StartCoroutine(_loadMenu());
	}

	private IEnumerator _loadMenu()
	{
		return new _0024_loadMenu_00241268().GetEnumerator();
	}
}
