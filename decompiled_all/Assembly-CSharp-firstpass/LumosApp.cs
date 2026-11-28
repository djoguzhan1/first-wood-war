using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public class LumosApp
{
	public static void Ping()
	{
		Ping(sendPlayerInfo: false);
	}

	public static void Ping(bool sendPlayerInfo)
	{
		Dictionary<string, object> dictionary = new Dictionary<string, object>();
		dictionary.Add("player_id", Lumos.playerId);
		dictionary.Add("lumos_version", "0.9.1".ToString());
		Dictionary<string, object> dictionary2 = dictionary;
		if (sendPlayerInfo)
		{
			dictionary = new Dictionary<string, object>();
			dictionary.Add("language", Application.systemLanguage.ToString());
			Dictionary<string, object> dictionary3 = dictionary;
			if (Application.isWebPlayer)
			{
				dictionary3.Add("domain", Application.absoluteURL);
			}
			dictionary2.Add("player_info", dictionary3);
		}
		LumosWWW.Send("app.ping", dictionary2, delegate
		{
			IDictionary lastResponse = LumosWWW.lastResponse;
			if (!lastResponse.Contains("services_available"))
			{
				Lumos.Remove("Available services unknown.");
			}
			else
			{
				IList list = lastResponse["services_available"] as IList;
				if (list.Contains("none"))
				{
					Lumos.Remove("No services available. The game is either over quota or nonexistant.");
				}
				else
				{
					{
						IEnumerator enumerator = list.GetEnumerator();
						try
						{
							while (enumerator.MoveNext())
							{
								switch ((string)enumerator.Current)
								{
								case "system-info":
									Lumos.servicesAvailable.Add(Lumos.service.SystemInfo);
									break;
								case "events":
									Lumos.servicesAvailable.Add(Lumos.service.Events);
									break;
								case "logs":
									Lumos.servicesAvailable.Add(Lumos.service.Logs);
									break;
								case "feedback":
									Lumos.servicesAvailable.Add(Lumos.service.Feedback);
									break;
								case "realtime":
									Lumos.servicesAvailable.Add(Lumos.service.Realtime);
									break;
								}
							}
						}
						finally
						{
							IDisposable disposable = enumerator as IDisposable;
							if (disposable != null)
							{
								disposable.Dispose();
							}
						}
					}
					if (sendPlayerInfo)
					{
						LumosSystemInfo.Record();
					}
				}
			}
		});
	}
}
