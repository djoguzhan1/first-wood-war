using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using MEService;
using UnityEngine;

[Serializable]
public class Server : MonoBehaviourExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024checkConfig_00241814 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal int _0024ver_00241815;

			internal string _0024url_00241816;

			internal float _0024timeout_00241817;

			internal float _0024time_00241818;

			internal string _0024storePath_00241819;

			internal string _0024cachedAssetBundlePath_00241820;

			internal bool _0024loadFromCache_00241821;

			internal UnityEngine.WWW _0024www_00241822;

			internal UnityEngine.WWW _0024config_00241823;

			internal UnityEngine.WWW _0024configForCache_00241824;

			internal FileStream _0024cache_00241825;

			internal Server _0024self__00241826;

			public _0024(Server self_)
			{
				_0024self__00241826 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024ver_00241815 = 0;
					_0024url_00241816 = string.Empty;
					_0024timeout_00241817 = 5f;
					_0024time_00241818 = 0f;
					ServerDebug.Log("[ config ] Check internet connection");
					if (Service.instance.internetState != InternetState.Connected && currentConfigVersion == 0)
					{
						goto case 1;
					}
					ServerDebug.Log("[ config ] Loading started");
					_0024storePath_00241819 = Application.persistentDataPath;
					_0024cachedAssetBundlePath_00241820 = "file://" + _0024storePath_00241819 + "/config.unity3d";
					_0024loadFromCache_00241821 = false;
					ServerDebug.Log("[ config ] Local path: " + _0024cachedAssetBundlePath_00241820);
					if (Service.instance.internetState == InternetState.Connected)
					{
						_0024url_00241816 = pathUpdate + "/version.txt?r=" + UnityEngine.Random.Range(0, 999999);
						ServerDebug.Log("[ config ] Loading file: " + _0024url_00241816);
						_0024www_00241822 = new UnityEngine.WWW(_0024url_00241816);
						_0024www_00241822.threadPriority = ThreadPriority.High;
						goto case 2;
					}
					_0024ver_00241815 = currentConfigVersion;
					_0024url_00241816 = pathUpdate + "/config.unity3d";
					if (_0024ver_00241815 > 0)
					{
						_0024url_00241816 = _0024cachedAssetBundlePath_00241820;
						_0024loadFromCache_00241821 = true;
					}
					goto IL_02ad;
				case 2:
					if (!_0024www_00241822.isDone)
					{
						_0024time_00241818 += Time.deltaTime / _0024timeout_00241817;
						if (!(_0024time_00241818 < 1f) && _0024www_00241822.progress == 0f)
						{
							goto case 1;
						}
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					_0024url_00241816 = pathUpdate + "/config.unity3d";
					if (_0024www_00241822.isDone)
					{
						ServerDebug.Log("[ config ] DONE. Content: " + _0024www_00241822.text);
						if (_0024www_00241822.error != null && _0024www_00241822.error.Trim() != string.Empty)
						{
							ServerDebug.Log("[ config ] [ error ] " + _0024www_00241822.error);
							_0024ver_00241815 = currentConfigVersion;
							_0024url_00241816 = _0024cachedAssetBundlePath_00241820;
							_0024loadFromCache_00241821 = true;
						}
						else
						{
							int.TryParse(_0024www_00241822.text.Trim(), out _0024ver_00241815);
							if (_0024ver_00241815 == 0)
							{
								goto case 1;
							}
						}
					}
					goto IL_02ad;
				case 3:
					if (!_0024config_00241823.isDone)
					{
						_0024time_00241818 += Time.deltaTime / _0024timeout_00241817;
						if (_0024time_00241818 < 1f || _0024config_00241823.progress != 0f)
						{
							result = (YieldDefault(3) ? 1 : 0);
							break;
						}
					}
					else
					{
						ServerDebug.Log("[ config ] Loaded.");
						if (!_0024config_00241823.isDone)
						{
							goto IL_0528;
						}
						ServerDebug.Log("[ config ] DONE");
						if (_0024config_00241823.error != null)
						{
							ServerDebug.Log("[ config ] [ error ] " + _0024config_00241823.error);
						}
						else if (_0024ver_00241815 != 0)
						{
							if (!_0024loadFromCache_00241821)
							{
								_0024configForCache_00241824 = new UnityEngine.WWW(_0024url_00241816 + "?r=" + UnityEngine.Random.Range(0, 999999));
								_0024configForCache_00241824.threadPriority = ThreadPriority.High;
								goto case 4;
							}
							goto IL_04d7;
						}
					}
					goto case 1;
				case 4:
					if (!_0024configForCache_00241824.isDone)
					{
						_0024time_00241818 += Time.deltaTime / _0024timeout_00241817;
						if (_0024time_00241818 < 1f || _0024configForCache_00241824.progress != 0f)
						{
							result = (YieldDefault(4) ? 1 : 0);
							break;
						}
					}
					if (_0024configForCache_00241824.isDone && _0024configForCache_00241824.error == null)
					{
						_0024cache_00241825 = new FileStream(_0024cachedAssetBundlePath_00241820, FileMode.Create);
						_0024cache_00241825.Write(_0024configForCache_00241824.bytes, 0, _0024configForCache_00241824.bytes.Length);
						_0024cache_00241825.Close();
					}
					goto IL_04d7;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0528:
					YieldDefault(1);
					goto case 1;
					IL_02ad:
					ServerDebug.Log("[ config ] Check version: " + _0024ver_00241815);
					ServerDebug.Log("[ config ] Loading file: " + _0024url_00241816);
					_0024config_00241823 = new UnityEngine.WWW(_0024url_00241816);
					_0024config_00241823.threadPriority = ThreadPriority.High;
					goto case 3;
					IL_04d7:
					if (_0024config_00241823.assetBundle != null)
					{
						_0024self__00241826.bundle = _0024config_00241823.assetBundle;
					}
					currentConfigVersion = _0024ver_00241815;
					ServerDebug.Log("[ config ] Current version: " + _0024ver_00241815);
					goto IL_0528;
				}
				return (byte)result != 0;
			}
		}

		internal Server _0024self__00241827;

		public _0024checkConfig_00241814(Server self_)
		{
			_0024self__00241827 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024self__00241827);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_checkOffers_00241828 : GenericGenerator<UnityEngine.WWW>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<UnityEngine.WWW>, IEnumerator
		{
			internal string _0024answer_00241829;

			internal string _0024url_00241830;

			internal WWWForm _0024form_00241831;

			internal UnityEngine.WWW _0024www_00241832;

			internal int _0024offers_00241833;

			internal string _0024offersLink_00241834;

			internal string[] _0024str_00241835;

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024answer_00241829 = string.Empty;
					_0024url_00241830 = pathSystem + Keys.serverOffersController;
					_0024form_00241831 = new WWWForm();
					_0024form_00241831.AddField("uid", SystemInfo.deviceUniqueIdentifier);
					_0024www_00241832 = new UnityEngine.WWW(_0024url_00241830, _0024form_00241831);
					result = (Yield(2, _0024www_00241832) ? 1 : 0);
					break;
				case 2:
					_0024offers_00241833 = 0;
					_0024offersLink_00241834 = string.Empty;
					if (_0024www_00241832.isDone && _0024www_00241832.error == null)
					{
						_0024str_00241835 = _0024www_00241832.text.Split("|"[0]);
						if (!RuntimeServices.EqualityOperator(_0024str_00241835, null) && _0024str_00241835.Length == 2 && int.Parse(_0024str_00241835[0]) == 1)
						{
							_0024offers_00241833 = 1;
							_0024offersLink_00241834 = _0024str_00241835[1];
						}
					}
					Keys.tapJoyURL = _0024offersLink_00241834;
					PlayerPrefsExt.SetInt("Offers.enabled", _0024offers_00241833);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<UnityEngine.WWW> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_checkBullets_00241836 : GenericGenerator<UnityEngine.WWW>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<UnityEngine.WWW>, IEnumerator
		{
			internal string _0024answer_00241837;

			internal string _0024url_00241838;

			internal WWWForm _0024form_00241839;

			internal UnityEngine.WWW _0024www_00241840;

			internal int _0024b2_00241841;

			internal int _0024b3_00241842;

			internal string[] _0024str_00241843;

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024answer_00241837 = string.Empty;
					_0024url_00241838 = pathSystem + Keys.serverBulletsController;
					_0024form_00241839 = new WWWForm();
					_0024form_00241839.AddField("uid", SystemInfo.deviceUniqueIdentifier);
					_0024www_00241840 = new UnityEngine.WWW(_0024url_00241838, _0024form_00241839);
					result = (Yield(2, _0024www_00241840) ? 1 : 0);
					break;
				case 2:
					_0024b2_00241841 = 2;
					_0024b3_00241842 = 3;
					if (_0024www_00241840.isDone && _0024www_00241840.error == null)
					{
						_0024str_00241843 = _0024www_00241840.text.Split("|"[0]);
						if (!RuntimeServices.EqualityOperator(_0024str_00241843, null) && _0024str_00241843.Length == 3 && int.Parse(_0024str_00241843[0]) == 1)
						{
							_0024b2_00241841 = int.Parse(_0024str_00241843[1]);
							_0024b3_00241842 = int.Parse(_0024str_00241843[2]);
						}
					}
					PlayerPrefs.SetInt("Cost.bullets.2", _0024b2_00241841);
					PlayerPrefs.SetInt("Cost.bullets.3", _0024b3_00241842);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<UnityEngine.WWW> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_checkSales_00241844 : GenericGenerator<UnityEngine.WWW>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<UnityEngine.WWW>, IEnumerator
		{
			internal string _0024answer_00241845;

			internal string _0024url_00241846;

			internal WWWForm _0024form_00241847;

			internal UnityEngine.WWW _0024www_00241848;

			internal string _0024saleOld_00241849;

			internal string _0024saleNew_00241850;

			internal string _0024saleIcon_00241851;

			internal int _0024saleValue_00241852;

			internal string[] _0024str_00241853;

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024answer_00241845 = string.Empty;
					_0024url_00241846 = pathSystem + Keys.serverSalesController;
					_0024form_00241847 = new WWWForm();
					_0024form_00241847.AddField("uid", SystemInfo.deviceUniqueIdentifier);
					_0024www_00241848 = new UnityEngine.WWW(_0024url_00241846, _0024form_00241847);
					result = (Yield(2, _0024www_00241848) ? 1 : 0);
					break;
				case 2:
					_0024saleOld_00241849 = string.Empty;
					_0024saleNew_00241850 = string.Empty;
					_0024saleIcon_00241851 = string.Empty;
					_0024saleValue_00241852 = 0;
					if (_0024www_00241848.isDone && _0024www_00241848.error == null)
					{
						_0024str_00241853 = _0024www_00241848.text.Split("|"[0]);
						if (!RuntimeServices.EqualityOperator(_0024str_00241853, null) && _0024str_00241853.Length == 5 && int.Parse(_0024str_00241853[0]) == 1)
						{
							_0024saleOld_00241849 = _0024str_00241853[1];
							_0024saleNew_00241850 = _0024str_00241853[2];
							_0024saleIcon_00241851 = _0024str_00241853[3];
							_0024saleValue_00241852 = int.Parse(_0024str_00241853[4]);
						}
					}
					PlayerPrefsExt.SetString("Sales.productIdentifierOld", _0024saleOld_00241849);
					PlayerPrefsExt.SetString("Sales.productIdentifierNew", _0024saleNew_00241850);
					PlayerPrefsExt.SetString("Sales.productIdentifierNewIcon", _0024saleIcon_00241851);
					PlayerPrefsExt.SetInt("Sales.productIdentifierNewValue", _0024saleValue_00241852);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		public override IEnumerator<UnityEngine.WWW> GetEnumerator()
		{
			//yield-return decompiler failed: Method not found
			return new _0024();
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_checkTime_00241854 : GenericGenerator<UnityEngine.WWW>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<UnityEngine.WWW>, IEnumerator
		{
			internal string _0024answer_00241855;

			internal string _0024url_00241856;

			internal WWWForm _0024form_00241857;

			internal UnityEngine.WWW _0024www_00241858;

			internal Server _0024self__00241859;

			public _0024(Server self_)
			{
				_0024self__00241859 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241859.serverDate = string.Empty;
					_0024answer_00241855 = string.Empty;
					_0024url_00241856 = pathSystem + Keys.serverDateController;
					_0024form_00241857 = new WWWForm();
					_0024form_00241857.AddField("uid", SystemInfo.deviceUniqueIdentifier);
					_0024www_00241858 = new UnityEngine.WWW(_0024url_00241856, _0024form_00241857);
					result = (Yield(2, _0024www_00241858) ? 1 : 0);
					break;
				case 2:
					if (_0024www_00241858.isDone && _0024www_00241858.error == null)
					{
						_0024self__00241859.serverDate = _0024www_00241858.text;
					}
					PlayerPrefsExt.SetString("System.date", _0024self__00241859.serverDate);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Server _0024self__00241860;

		public _0024_checkTime_00241854(Server self_)
		{
			_0024self__00241860 = self_;
		}

		public override IEnumerator<UnityEngine.WWW> GetEnumerator()
		{
			return new _0024(_0024self__00241860);
		}
	}

	[NonSerialized]
	public static string pathUpdate = Keys.serverUpdateUrl;

	[NonSerialized]
	public static string pathSystem = Keys.serverSystemUrl;

	[NonSerialized]
	public static Server instance;

	[NonSerialized]
	public static int currentConfigVersion = 1;

	public int serverGold;

	public int serverExp;

	public string serverDate;

	private bool timeChecked;

	private bool salesChecked;

	private bool offersChecked;

	private bool bulletsChecked;

	private AssetBundle bundle;

	public Server()
	{
		serverDate = string.Empty;
	}

	public static void Reset(Server instance)
	{
		Server.instance = instance;
		Server.instance.timeChecked = false;
		Server.instance.salesChecked = false;
		Server.instance.offersChecked = false;
	}

	public static int getCurrentGold()
	{
		return 0;
	}

	public static string getCurrentDate()
	{
		return null;
	}

	public static int getCurrentExp()
	{
		return 0;
	}

	public static void setCurrentExp(int value)
	{
	}

	public static void setCurrentGold(int value)
	{
	}

	public virtual IEnumerator checkConfig()
	{
		return new _0024checkConfig_00241814(this).GetEnumerator();
	}

	public virtual void unloadBundle()
	{
		if (bundle != null)
		{
			bundle.Unload(unloadAllLoadedObjects: false);
		}
	}

	public virtual void checkOffers()
	{
		if (Service.instance.internetState == InternetState.Connected && timeChecked && !offersChecked)
		{
			offersChecked = true;
			StartCoroutine(_checkOffers());
		}
	}

	public virtual IEnumerator _checkOffers()
	{
		return new _0024_checkOffers_00241828().GetEnumerator();
	}

	public virtual void checkBullets()
	{
		if (Service.instance.internetState == InternetState.Connected && timeChecked && !bulletsChecked)
		{
			bulletsChecked = true;
			StartCoroutine(_checkBullets());
		}
	}

	public virtual IEnumerator _checkBullets()
	{
		return new _0024_checkBullets_00241836().GetEnumerator();
	}

	public virtual void checkSales()
	{
		if (Service.instance.internetState == InternetState.Connected && timeChecked && !salesChecked)
		{
			salesChecked = true;
			StartCoroutine(_checkSales());
		}
	}

	public virtual IEnumerator _checkSales()
	{
		return new _0024_checkSales_00241844().GetEnumerator();
	}

	public virtual void checkTime()
	{
		if (Service.instance.internetState == InternetState.Connected && !timeChecked)
		{
			timeChecked = true;
			StartCoroutine(_checkTime());
		}
	}

	private IEnumerator _checkTime()
	{
		return new _0024_checkTime_00241854(this).GetEnumerator();
	}
}
