using System;
using System.Collections;
using System.Collections.Generic;
using System.Net;
using UnityEngine;
namespace MEService
{
	public class WWW
	{
		public enum Method
		{
			Init,
			Register,
			GetUserInfo,
			SetUserInfo,
			GetKeys,
			CreateSlot,
			GetStoreItems,
			CheckStoreTransaction,
			Extention,
			SaveUserName,
			GetScores
		}

		public enum ResponseState
		{
			ServerError,
			Success,
			Failed,
			OfflineMode
		}

		private UnityEngine.WWW www;

		private Action<ResponseState, IDictionary> callback;

		private Method method;

		private string extMethod;

		private WWWForm form;

		private bool ready;

		private int _iteration;

		private bool _checkIteration;

		public WWW(Method method, Action<ResponseState, IDictionary> callback)
		{
			WWW wWW = this;
			_checkIteration = false;
			ready = false;
			bool withSystemInfo = false;
			if (method == Method.Init)
			{
				method = Method.Register;
				withSystemInfo = true;
			}
			this.method = method;
			this.callback = callback;
			form = new WWWForm();
			int listlogCount = PlayerPrefs.GetInt("MEService.event.listlog", 0);
			string listlogHash = PlayerPrefs.GetString("MEService.event.listlog.hash", string.Empty);
			Threading.AddTask(() => wWW.getFormHeaders(withSystemInfo, listlogCount, listlogHash), headersGot);
		}

		public WWW(Method method, Dictionary<string, string> postData, Action<ResponseState, IDictionary> callback)
		{
			WWW wWW = this;
			_checkIteration = false;
			ready = false;
			bool withSystemInfo = false;
			if (method == Method.Init)
			{
				method = Method.Register;
				withSystemInfo = true;
			}
			if (method == Method.Extention)
			{
				string value = string.Empty;
				if (postData.TryGetValue("method", out value))
				{
					extMethod = value;
				}
			}
			this.method = method;
			this.callback = callback;
			form = new WWWForm();
			int listlogCount = PlayerPrefs.GetInt("MEService.event.listlog", 0);
			string listlogHash = PlayerPrefs.GetString("MEService.event.listlog.hash", string.Empty);
			Threading.AddTask(() => wWW.getFormHeaders(postData, withSystemInfo, listlogCount, listlogHash), headersGot);
		}

		private void headersGot(WWWForm formHeaders)
		{
			ServicePointManager.Expect100Continue = false;
			www = new UnityEngine.WWW(GetURL((method != Method.Extention) ? method.ToString() : extMethod), formHeaders);
			ready = true;
		}

		public void CheckIteration(int iteration, int hash)
		{
			_iteration = iteration;
			_checkIteration = true;
		}

		public IEnumerator Wait()
		{
			while (!ready)
			{
				yield return false;
			}
			if (www == null)
			{
				yield return false;
			}
			yield return www;
			if (www == null)
			{
				yield break;
			}
			while (!www.isDone)
			{
				yield return false;
			}
			if (string.IsNullOrEmpty(www.error))
			{
				string text = www.text;
				Threading.AddTask(delegate
				{
					IDictionary result = null;
					if (Misc.CheckAnswer(text))
					{
						result = Misc.ParseJson(Misc.GetAnswerText(text));
					}
					return result;
				}, answerChecked);
			}
			else
			{
				RaiseCallback(ResponseState.OfflineMode, null);
			}
		}

		private void answerChecked(IDictionary json)
		{
			if (json != null && (string)json["status"] == "TRUE")
			{
				Service.instance.SetInternetState(InternetState.Connected);
				RaiseCallback(ResponseState.Success, json);
			}
			else
			{
				Service.instance.SetInternetState(InternetState.Disconnected);
				RaiseCallback(ResponseState.Failed, null);
			}
		}

		private void RaiseCallback(ResponseState state, IDictionary json)
		{
			if (!_checkIteration || _iteration == Service.instance.registerUserIteration)
			{
				if (state == ResponseState.Success && method == Method.Register)
				{
					Service.offlineLogs.Clear();
				}
				if (callback != null)
				{
					callback(state, json);
				}
			}
		}

		public static string GetURL(Method method)
		{
			return GetURL(method.ToString());
		}

		public static string GetURL(string method)
		{
			return Config.ServiceURL + "/" + method.ToLower() + ".php";
		}

		private WWWForm getFormHeaders(bool withSystemInfo, int listlogCount, string listlogHash)
		{
			return getFormHeaders(null, withSystemInfo, listlogCount, listlogHash);
		}

		private WWWForm getFormHeaders(Dictionary<string, string> postData, bool withSystemInfo, int listlogCount, string listlogHash)
		{
			if (postData == null)
			{
				postData = new Dictionary<string, string>();
			}
			postData.Add("me-id", Config.ServiceID.ToString());
			postData.Add("me-uid", SysInfo.deviceUniqueIdentifier);
			postData.Add("me-aid", SysInfo.deviceAccountIdentifier);
			postData.Add("me-sid", Service.user.slotId.ToString());
			postData.Add("me-ip", SysInfo.ip);
			postData.Add("me-uname", Service.user.username);
			postData.Add("me-hc", Service.GetOperationId().ToString());
			postData.Add("me-plt", "android");
			string value = "FREE";
			postData.Add("me-ver", value);
			postData.Add("me-ol-size", listlogCount.ToString());
			postData.Add("me-ol-hash", listlogHash.ToString());
			if (withSystemInfo)
			{
				postData.Add("mes-mdl", SysInfo.deviceModel.ToString());
				postData.Add("mes-typ", SysInfo.deviceType.ToString());
				postData.Add("mes-os", SysInfo.operatingSystem.ToString());
				postData.Add("mes-mem", SysInfo.systemMemorySize.ToString());
				postData.Add("mes-cpu", SysInfo.processorCount.ToString());
			}
			if (postData != null)
			{
				string text = string.Empty;
				foreach (KeyValuePair<string, string> postDatum in postData)
				{
					string text2 = (string.IsNullOrEmpty(postDatum.Key) ? string.Empty : postDatum.Key);
					string text3 = (string.IsNullOrEmpty(postDatum.Value) ? string.Empty : postDatum.Value);
					text = text + text2 + text3;
					form.AddField(text2, text3);
				}
				form.AddField("me-hash", Misc.GenerateHash(text));
			}
			return form;
		}
	}
}
